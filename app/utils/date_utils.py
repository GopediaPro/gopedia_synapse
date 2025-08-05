from datetime import datetime
import re


def format_datetime(dt: datetime, format_type: str = "default") -> str:
    """날짜시간 포맷팅"""
    if format_type == "korean":
        return dt.strftime("%Y년 %m월 %d일 %H시 %M분")
    elif format_type == "date_only":
        return dt.strftime("%Y-%m-%d")
    elif format_type == "iso":
        return dt.isoformat()
    else:
        return dt.strftime("%Y-%m-%d %H:%M:%S")


def parse_github_datetime(dt_str: str) -> datetime:
    """GitHub API 날짜 문자열을 datetime으로 변환"""
    try:
        # GitHub API는 ISO 8601 형식 사용
        return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
    except ValueError:
        # 대체 파싱 시도
        return datetime.strptime(dt_str, "%Y-%m-%dT%H:%M:%SZ")


def get_time_ago(dt: datetime) -> str:
    """상대적 시간 표현"""
    now = datetime.utcnow()
    diff = now - dt.replace(tzinfo=None)
    
    if diff.days > 0:
        return f"{diff.days}일 전"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours}시간 전"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes}분 전"
    else:
        return "방금 전"


def is_recent(dt: datetime, days: int = 7) -> bool:
    """최근 N일 이내인지 확인"""
    now = datetime.utcnow()
    diff = now - dt.replace(tzinfo=None)
    return diff.days <= days


def get_date_range_filter(since_days: int = None, until_days: int = None) -> dict:
    """날짜 범위 필터 생성"""
    now = datetime.utcnow()
    filters = {}
    
    if since_days is not None:
        since_date = now - timedelta(days=since_days)
        filters['since'] = since_date
    
    if until_days is not None:
        until_date = now - timedelta(days=until_days)
        filters['until'] = until_date
    
    return filters
