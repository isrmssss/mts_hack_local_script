PIPELINE_CONFIGS = {
    'full': {
        'plan': {
            'max_clarifications': 3,
            'use_rag': True,
            'validation_levels': 5,
            'timeout_seconds': 120
        },
        'build': {
            'max_retries': 2,
            'test_execution': True,
            'validation_levels': 4,
            'timeout_seconds': 180
        },
        'review': {
            'review_levels': 5,
            'timeout_seconds': 120
        }
    },
    'simplified': {
        'plan': {
            'max_clarifications': 1,
            'use_rag': True,
            'validation_levels': 2,
            'timeout_seconds': 60
        },
        'build': {
            'max_retries': 1,
            'test_execution': False,
            'validation_levels': 2,
            'timeout_seconds': 90
        },
        'review': {
            'review_levels': 3,
            'timeout_seconds': 60
        }
    }
}


def get_pipeline_config(mode: str = 'full') -> dict:
    """Get pipeline configuration for specified mode"""
    return PIPELINE_CONFIGS.get(mode, PIPELINE_CONFIGS['full'])


def get_plan_config(mode: str = 'full') -> dict:
    """Get plan pipeline configuration"""
    return get_pipeline_config(mode).get('plan', {})


def get_build_config(mode: str = 'full') -> dict:
    """Get build pipeline configuration"""
    return get_pipeline_config(mode).get('build', {})


def get_review_config(mode: str = 'full') -> dict:
    """Get review pipeline configuration"""
    return get_pipeline_config(mode).get('review', {})


def get_max_clarifications(mode: str = 'full') -> int:
    """Get max clarifications for plan pipeline"""
    return get_plan_config(mode).get('max_clarifications', 3)


def get_max_retries(mode: str = 'full') -> int:
    """Get max retries for build pipeline"""
    return get_build_config(mode).get('max_retries', 2)


def get_timeout(mode: str = 'full', pipeline: str = 'plan') -> int:
    """Get timeout for specified pipeline"""
    configs = get_pipeline_config(mode)
    return configs.get(pipeline, {}).get('timeout_seconds', 120)