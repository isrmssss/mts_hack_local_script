import re
import subprocess
import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class VramMonitor:
    """VRAM monitoring using nvidia-smi"""
    
    @staticmethod
    def get_vram_usage() -> Optional[Dict[str, float]]:
        """Get VRAM usage from nvidia-smi"""
        try:
            result = subprocess.run(
                [
                    'nvidia-smi',
                    '--query-gpu=memory.total,memory.used,memory.free',
                    '--format=csv,nounits,noheader'
                ],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode != 0:
                logger.warning("nvidia-smi command failed")
                return None
            
            output = result.stdout.strip()
            if not output:
                logger.warning("nvidia-smi returned empty output")
                return None
            
            values = [float(x.strip()) for x in output.split(',')]
            
            if len(values) >= 3:
                total_mb = values[0]
                used_mb = values[1]
                free_mb = values[2]
                
                return {
                    'total_mb': total_mb,
                    'used_mb': used_mb,
                    'free_mb': free_mb,
                    'used_percent': (used_mb / total_mb * 100) if total_mb > 0 else 0,
                    'total_gb': total_mb / 1024,
                    'used_gb': used_mb / 1024,
                    'free_gb': free_mb / 1024
                }
            
            return None
            
        except FileNotFoundError:
            logger.warning("nvidia-smi not found - GPU monitoring unavailable")
            return None
        except subprocess.TimeoutExpired:
            logger.error("nvidia-smi timeout")
            return None
        except Exception as e:
            logger.error(f"Error getting VRAM usage: {e}")
            return None
    
    @staticmethod
    def check_vram_status(warn_threshold_gb: float = 7.5, critical_threshold_gb: float = 8.0) -> Optional[Dict]:
        """Check VRAM status against thresholds"""
        usage = VramMonitor.get_vram_usage()
        
        if not usage:
            return None
        
        used_gb = usage['used_gb']
        total_gb = usage['total_gb']
        
        status = 'ok'
        if used_gb >= critical_threshold_gb:
            status = 'critical'
        elif used_gb >= warn_threshold_gb:
            status = 'warning'
        
        return {
            'status': status,
            'used_gb': round(used_gb, 2),
            'total_gb': round(total_gb, 2),
            'used_percent': round(usage['used_percent'], 1),
            'warn_threshold_gb': warn_threshold_gb,
            'critical_threshold_gb': critical_threshold_gb
        }
    
    @staticmethod
    def get_process_memory() -> Optional[Dict]:
        """Get memory usage of current process"""
        try:
            import psutil
            process = psutil.Process()
            memory_info = process.memory_info()
            return {
                'rss_mb': memory_info.rss / (1024 * 1024),
                'vms_mb': memory_info.vms / (1024 * 1024)
            }
        except (ImportError, Exception) as e:
            logger.warning(f"Could not get process memory: {e}")
            return None


__all__ = ["VramMonitor"]