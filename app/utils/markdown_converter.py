import re
from typing import Dict, Any
from markdown import markdown
from html2text import html2text


def clean_markdown(text: str) -> str:
    """마크다운 텍스트 정리"""
    if not text:
        return ""
    
    # 연속된 빈 줄 제거
    text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)
    
    # 앞뒤 공백 제거
    text = text.strip()
    
    return text


def github_markdown_to_outline(text: str) -> str:
    """GitHub 마크다운을 Outline 형식으로 변환"""
    if not text:
        return ""
    
    # GitHub 특수 문법 처리
    text = convert_github_syntax(text)
    
    # 기본 마크다운 정리
    text = clean_markdown(text)
    
    return text


def convert_github_syntax(text: str) -> str:
    """GitHub 특수 문법을 일반 마크다운으로 변환"""
    
    # GitHub 체크박스를 일반 텍스트로 변환
    text = re.sub(r'- \[x\]', '- ✅', text)
    text = re.sub(r'- \[ \]', '- ⬜', text)
    
    # GitHub 멘션을 일반 텍스트로 변환
    text = re.sub(r'@(\w+)', r'**@\1**', text)
    
    # GitHub 이슈/PR 참조를 링크로 변환 (예: #123)
    text = re.sub(r'#(\d+)', r'**#\1**', text)
    
    # 코드 블록 언어 표시 개선
    text = re.sub(r'```(\w+)', r'```\1', text)
    
    return text


def html_to_markdown(html_content: str) -> str:
    """HTML을 마크다운으로 변환"""
    if not html_content:
        return ""
    
    # html2text 라이브러리 사용
    h = html2text.HTML2Text()
    h.ignore_links = False
    h.ignore_images = False
    h.ignore_emphasis = False
    h.body_width = 0  # 줄바꿈 제한 없음
    
    markdown_text = h.handle(html_content)
    return clean_markdown(markdown_text)


def markdown_to_html(markdown_content: str) -> str:
    """마크다운을 HTML로 변환"""
    if not markdown_content:
        return ""
    
    # markdown 라이브러리 사용
    html_content = markdown(
        markdown_content,
        extensions=['codehilite', 'fenced_code', 'tables', 'toc']
    )
    
    return html_content


def extract_title_from_markdown(text: str) -> str:
    """마크다운에서 제목 추출"""
    if not text:
        return "제목 없음"
    
    lines = text.split('\n')
    for line in lines:
        line = line.strip()
        if line.startswith('# '):
            return line[2:].strip()
        elif line.startswith('## '):
            return line[3:].strip()
    
    # 제목을 찾지 못한 경우 첫 번째 줄 사용
    first_line = lines[0].strip() if lines else ""
    return first_line[:50] + "..." if len(first_line) > 50 else first_line or "제목 없음"


def add_table_of_contents(text: str) -> str:
    """마크다운에 목차 추가"""
    if not text:
        return text
    
    lines = text.split('\n')
    toc_lines = []
    content_lines = []
    
    # 헤더 추출
    headers = []
    for line in lines:
        if line.startswith('#'):
            level = len(line) - len(line.lstrip('#'))
            title = line.lstrip('# ').strip()
            if title:
                headers.append((level, title))
    
    # 목차가 있을 만큼 헤더가 많은 경우에만 목차 추가
    if len(headers) >= 3:
        toc_lines.append("## 📋 목차\n")
        for level, title in headers:
            indent = "  " * (level - 1)
            toc_lines.append(f"{indent}- {title}")
        toc_lines.append("\n---\n")
    
    return '\n'.join(toc_lines + [text])


def format_code_blocks(text: str) -> str:
    """코드 블록 포맷팅 개선"""
    if not text:
        return text
    
    # 인라인 코드를 강조 표시로 변경
    text = re.sub(r'`([^`\n]+)`', r'**`\1`**', text)
    
    return text


def create_outline_document_structure(
    title: str,
    github_url: str,
    github_type: str,
    metadata: Dict[str, Any],
    content: str
) -> str:
    """Outline 문서 구조 생성"""
    
    # 이모지 선택
    emoji_map = {
        "issue": "🐛",
        "pull_request": "🔀",
        "bug": "🐛",
        "feature": "✨",
        "documentation": "📝",
        "enhancement": "⬆️"
    }
    
    emoji = emoji_map.get(github_type, "📄")
    
    # 메타데이터 섹션 생성
    meta_lines = [
        f"# {emoji} {title}",
        "",
        "## 📋 기본 정보",
        f"- **타입**: {github_type.title()}",
        f"- **상태**: {metadata.get('state', 'Unknown').upper()}",
        f"- **작성자**: [@{metadata.get('author', 'Unknown')}]({metadata.get('author_url', '#')})",
        f"- **생성일**: {metadata.get('created_at', 'Unknown')}",
        f"- **수정일**: {metadata.get('updated_at', 'Unknown')}",
        f"- **GitHub URL**: [{github_url}]({github_url})",
        ""
    ]
    
    # 라벨이 있는 경우 추가
    if metadata.get('labels'):
        labels_text = ", ".join([f"`{label}`" for label in metadata['labels']])
        meta_lines.extend([
            "## 🏷️ 라벨",
            labels_text,
            ""
        ])
    
    # 담당자가 있는 경우 추가
    if metadata.get('assignees'):
        assignees_text = ", ".join([f"@{assignee}" for assignee in metadata['assignees']])
        meta_lines.extend([
            "## 👥 담당자",
            assignees_text,
            ""
        ])
    
    # 본문 내용 추가
    meta_lines.extend([
        "## 📝 내용",
        "",
        content if content else "*내용이 없습니다.*",
        "",
        "---",
        f"*이 문서는 GitHub {github_type.title()}에서 자동으로 동기화되었습니다.*"
    ])
    
    return '\n'.join(meta_lines)
