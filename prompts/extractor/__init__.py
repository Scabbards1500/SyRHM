# -*- coding: utf-8 -*-
"""
Extractor prompts module
"""

from .extractor_prompt import (
    get_extraction_prompt,
    format_retrieved_info,
    get_question_by_dataset,
    BASE_EXTRACTION_PROMPT,
    FHM_EXTRACTION_PROMPT,
    MAMI_EXTRACTION_PROMPT,
    HARM_EXTRACTION_PROMPT
)

__all__ = [
    'get_extraction_prompt',
    'format_retrieved_info', 
    'get_question_by_dataset',
    'BASE_EXTRACTION_PROMPT',
    'FHM_EXTRACTION_PROMPT',
    'MAMI_EXTRACTION_PROMPT',
    'HARM_EXTRACTION_PROMPT'
]
