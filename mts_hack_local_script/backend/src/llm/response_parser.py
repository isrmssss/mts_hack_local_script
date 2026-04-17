from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Union
import json
import re
import logging

logger = logging.getLogger(__name__)


@dataclass
class ParsingRequest:
    llm_text: str
    expected_format: str


@dataclass
class ParsedResponse:
    content: Union[str, Dict, Any]
    type: str
    valid: bool
    error: Optional[str] = None
    raw_text: str = ""
    metadata: Dict = field(default_factory=dict)


class ResponseParser:
    def parse(self, request: ParsingRequest) -> ParsedResponse:
        text = request.llm_text.strip()

        if request.expected_format == 'json':
            return self._parse_json(text)
        elif request.expected_format == 'lua':
            return self._parse_lua(text)
        elif request.expected_format == 'text':
            return self._parse_text(text)
        elif request.expected_format == 'mixed':
            return self._parse_mixed(text)
        else:
            return ParsedResponse(
                content="",
                type="unknown",
                valid=False,
                error=f"Unknown format: {request.expected_format}",
                raw_text=text
            )

    def _parse_json(self, text: str) -> ParsedResponse:
        match = re.search(r'```(?:json)?\s*(.*?)\s*```', text, re.DOTALL)
        json_text = match.group(1) if match else text

        try:
            content = json.loads(json_text)
            return ParsedResponse(
                content=content,
                type='json',
                valid=True,
                raw_text=text
            )
        except json.JSONDecodeError as e:
            logger.warning(f"JSON parse error: {e}")
            return ParsedResponse(
                content={},
                type='json',
                valid=False,
                error=f"Invalid JSON: {str(e)}",
                raw_text=text
            )

    def _parse_lua(self, text: str) -> ParsedResponse:
        match = re.search(r'lua\{(.*?)\}lua', text, re.DOTALL)
        if match:
            code = match.group(1)
        else:
            match = re.search(r'```lua\s*(.*?)\s*```', text, re.DOTALL)
            code = match.group(1).strip() if match else text.strip()

        if not code:
            return ParsedResponse(
                content="",
                type='lua',
                valid=False,
                error="No Lua code found",
                raw_text=text
            )

        return ParsedResponse(
            content=code,
            type='lua',
            valid=True,
            raw_text=text,
            metadata={'wrapped': 'lua{}lua' in text}
        )

    def _parse_text(self, text: str) -> ParsedResponse:
        return ParsedResponse(
            content=text,
            type='text',
            valid=True,
            raw_text=text
        )

    def _parse_mixed(self, text: str) -> ParsedResponse:
        result = {'text': text, 'json': None, 'lua': None}

        json_match = re.search(r'```(?:json)?\s*(.*?)\s*```', text, re.DOTALL)
        if json_match:
            try:
                result['json'] = json.loads(json_match.group(1))
            except:
                pass

        lua_match = re.search(r'lua\{(.*?)\}lua', text, re.DOTALL)
        if lua_match:
            result['lua'] = lua_match.group(1).strip()

        return ParsedResponse(
            content=result,
            type='mixed',
            valid=True,
            raw_text=text
        )