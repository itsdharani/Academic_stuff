from config.spark_config import PHASE_EXPORTS


def export_path(phase, name):
    """e.g. export_path('phase0', 'postings') -> .../exports/v0/postings"""
    return f"{PHASE_EXPORTS[phase]}/{name}"
