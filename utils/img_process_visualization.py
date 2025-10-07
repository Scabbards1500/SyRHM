import os
import json
from PIL import Image, ImageDraw, ImageFont

def get_image_ids(image_dir):
    """Get all image IDs (without extension) in the specified directory"""
    if not os.path.isdir(image_dir):
        print(f"Error: Image directory not found at {image_dir}")
        return []
    return [os.path.splitext(f)[0] for f in os.listdir(image_dir) if f.endswith(('.png', '.jpg', '.jpeg'))]

def find_item_by_id(filepath, item_id):
    """Load a JSON file and find an entry by ID."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        for item in data:
            if str(item.get("id")) == str(item_id):
                return item
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Warning: Could not read or parse {filepath}: {e}")
    except Exception as e:
        print(f"An unexpected error occurred in find_item_by_id for {filepath}: {e}")
    return None

def load_processing_steps(output_dir, image_id):
    """
    Load real data for all processing steps based on image ID and organize by stage.
    """
    steps = {
        "PARSER": {},
        "TRANSLATOR": {},
        "PLANNER": {},
        "SOLVER": {}
    }
    
    # 1. Parser
    parser_file = os.path.join(output_dir, "MAMI_parsered.json")
    parser_data = find_item_by_id(parser_file, image_id)
    if parser_data:
        steps["PARSER"]["Label"] = parser_data.get("label", "N/A")
        steps["PARSER"]["Elements"] = parser_data.get("elements", "N/A")
        steps["PARSER"]["Description"] = parser_data.get("description", "N/A")

    # 2. Translator
    translator_file = os.path.join(output_dir, "MAMI_translator_output.json")
    translator_data = find_item_by_id(translator_file, image_id)
    if translator_data:
        steps["TRANSLATOR"]["Symbolic Description"] = translator_data.get("symbolic_description", "N/A")

    # 3. Planner
    planner_file = os.path.join(output_dir, "MAMI_planner_output.json")
    planner_data = find_item_by_id(planner_file, image_id)
    if planner_data:
        steps["PLANNER"]["Symbolic Plan"] = planner_data.get("symbolic_plan", "N/A")

    # 4. Solver
    solver_file = os.path.join(output_dir, "MAMI_solver_output.json")
    solver_data = find_item_by_id(solver_file, image_id)
    if solver_data:
        steps["SOLVER"]["label"] = solver_data.get("label", "N/A")
        steps["SOLVER"]["Symbolic Solution"] = solver_data.get("symbolic_solution", "N/A")

        
    # Filter out empty sections
    return {stage: data for stage, data in steps.items() if data}

def create_visualization(image_path, steps_by_stage, output_path):
    """Create and save visualization image, add main titles for each stage, and preserve JSON format"""
    try:
        original_image = Image.open(image_path).convert("RGBA")
    except FileNotFoundError:
        print(f"Error: Image not found at {image_path}")
        return

    # --- Define styles ---
    heading_font_size = 24
    font_size = 20
    try:
        heading_font = ImageFont.truetype("arialbd.ttf", heading_font_size)
    except IOError:
        heading_font = ImageFont.load_default()

    font = None
    font_candidates = ["seguisym.ttf", "DejaVuSans.ttf", "arial.ttf", "msyh.ttc"]
    for font_name in font_candidates:
        try:
            font = ImageFont.truetype(font_name, font_size)
            break
        except IOError:
            continue
    if not font:
        font = ImageFont.load_default()

    text_color = (0, 0, 0)
    bg_color = (255, 255, 255)
    padding = 20
    indent = 20
    line_height = font_size + 10
    heading_line_height = heading_font_size + 12
    max_text_width = original_image.width - 2 * padding
    
    # --- Text formatting and line wrapping helper function ---
    def format_and_wrap_value(value, font, max_width):
        if isinstance(value, list):
            text_block = '\n'.join(str(item) for item in value)
        elif isinstance(value, dict):
            text_block = json.dumps(value, indent=2, ensure_ascii=False)
        else:
            text_block = str(value)

        final_lines = []
        for line in text_block.split('\n'):
            if font.getlength(line) <= max_width:
                final_lines.append(line)
            else:
                words = line.split(' ')
                current_line = ''
                for word in words:
                    if font.getlength(current_line + word + ' ') > max_width:
                        final_lines.append(current_line.strip())
                        current_line = word + ' '
                    else:
                        current_line += word + ' '
                final_lines.append(current_line.strip())
        return final_lines

    # --- 1. Calculate total height ---
    all_wrapped_lines = {}
    total_text_height = 0
    for stage, steps in steps_by_stage.items():
        all_wrapped_lines[stage] = {}
        total_text_height += heading_line_height + line_height
        if not steps: continue
        
        for key, value in steps.items():
            wrapped_value = format_and_wrap_value(value, font, max_text_width - indent)
            all_wrapped_lines[stage][key] = wrapped_value
            total_text_height += line_height  # Key height
            total_text_height += len(wrapped_value) * line_height # Value height
        
        total_text_height += line_height

    # --- 2. Create canvas ---
    canvas_height = original_image.height + total_text_height + padding * 2
    canvas = Image.new("RGBA", (original_image.width, int(canvas_height)), bg_color)
    canvas.paste(original_image, (0, 0))
    draw = ImageDraw.Draw(canvas)
    y_text = original_image.height + padding

    # --- 3. Draw text ---
    for stage, steps in steps_by_stage.items():
        draw.text((padding, y_text), stage, font=heading_font, fill=text_color)
        y_text += heading_line_height
        draw.line([(padding, y_text), (original_image.width - padding, y_text)], fill=(180, 180, 180), width=2)
        y_text += line_height

        if not steps: continue

        for key, value in steps.items():
            draw.text((padding, y_text), f"{key}:", font=font, fill=text_color)
            y_text += line_height
            
            wrapped_lines = all_wrapped_lines[stage][key]
            for line in wrapped_lines:
                draw.text((padding + indent, y_text), line, font=font, fill=text_color)
                y_text += line_height
        
        y_text += line_height

    # --- 4. Save ---
    canvas.convert("RGB").save(output_path, "PNG")
    print(f"Saved visualization to {output_path}")

def main():
    # Define directories
    mami_dir = "../dataset/MAMI"
    image_dir = os.path.join(mami_dir, "falseimg")
    output_data_dir = "../output/MAMI"
    output_vis_dir = "outputs/MAMI_visualized"
    
    os.makedirs(output_vis_dir, exist_ok=True)

    image_ids = get_image_ids(image_dir)
    if not image_ids:
        return

    print(f"Found {len(image_ids)} images to process.")

    for image_id in image_ids:
        img_path_jpg = os.path.join(image_dir, f"{image_id}.jpg")
        img_path_png = os.path.join(image_dir, f"{image_id}.png")
        
        if os.path.exists(img_path_jpg):
            img_path = img_path_jpg
        elif os.path.exists(img_path_png):
            img_path = img_path_png
        else:
            print(f"Warning: Image for ID {image_id} not found as jpg or png.")
            continue
            
        processing_steps = load_processing_steps(output_data_dir, image_id)
        
        if not processing_steps:
            print(f"No processing data found for ID {image_id}, skipping.")
            continue
            
        vis_output_path = os.path.join(output_vis_dir, f"{image_id}_visualization.png")
        create_visualization(img_path, processing_steps, vis_output_path)

if __name__ == "__main__":
    main()
