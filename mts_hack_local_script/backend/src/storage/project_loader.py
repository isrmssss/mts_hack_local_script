from pathlib import Path
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class ProjectLoader:
    """Project file and context loading"""
    
    def __init__(self, config):
        self.base_path = Path(config.PROJECT_BASE_PATH)
        self.config = config
    
    def list_projects(self) -> List[Dict]:
        projects = []
        if not self.base_path.exists():
            return projects
        
        for proj_dir in self.base_path.iterdir():
            if proj_dir.is_dir():
                local_md = (proj_dir / "local.md").exists()
                projects.append({
                    "id": proj_dir.name,
                    "path": str(proj_dir),
                    "name": proj_dir.name,
                    "local_md_exists": local_md,
                    "last_updated": proj_dir.stat().st_mtime
                })
        
        return projects
    
    def get_structure(self, project_path: str) -> Dict:
        proj_path = Path(project_path)
        
        if not proj_path.exists():
            return {"error": "Project not found"}
        
        files = []
        directories = {}
        
        for item in proj_path.rglob("*"):
            if item.is_file():
                if item.suffix in [".py", ".lua", ".json", ".md", ".txt"]:
                    files.append(item.relative_to(proj_path).as_posix())
            elif item.is_dir():
                directories[item.name] = len(list(item.iterdir()))
        
        important_files = {
            "local_md": str(proj_path / "local.md") if (proj_path / "local.md").exists() else None,
            "readme": str(proj_path / "README.md") if (proj_path / "README.md").exists() else None
        }
        
        return {"files": files[:10], "directories": directories, "important_files": important_files}
    
    def load_local_md(self, project_path: str) -> Optional[str]:
        local_md_path = Path(project_path) / "local.md"
        if not local_md_path.exists():
            return None
        
        with open(local_md_path, "r", encoding="utf-8") as f:
            return f.read()
    
    def update_local_md(self, project_path: str, content: str) -> bool:
        local_md_path = Path(project_path) / "local.md"
        try:
            with open(local_md_path, "w", encoding="utf-8") as f:
                f.write(content)
            return True
        except Exception as e:
            logger.error(f"Failed to update local.md: {e}")
            return False
    
    def initialize_local_md(self, project_path: str) -> bool:
        """
        Initialize local.md for a project if it doesn't exist.
        Uses the template from task-repo/local.md as baseline.
        """
        local_md_path = Path(project_path) / "local.md"
        
        # If already exists, don't overwrite
        if local_md_path.exists():
            logger.info(f"local.md already exists at {project_path}")
            return True
        
        try:
            # Try to load template from root task-repo
            template_path = Path(__file__).parent.parent.parent.parent / "local.md"
            
            if template_path.exists():
                with open(template_path, "r", encoding="utf-8") as f:
                    template_content = f.read()
                
                # Customize template with project-specific info
                customized = self._customize_template(template_content, project_path)
                
                # Write to project
                with open(local_md_path, "w", encoding="utf-8") as f:
                    f.write(customized)
                
                logger.info(f"Created local.md for project at {project_path}")
                return True
            else:
                logger.warning(f"Template local.md not found at {template_path}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to initialize local.md: {e}")
            return False
    
    def _customize_template(self, template: str, project_path: str) -> str:
        """Customize template with project-specific information"""
        from datetime import datetime
        
        # Replace placeholders with project info
        customized = template.replace(
            "**Last Updated**: 12 April 2026",
            f"**Last Updated**: {datetime.now().strftime('%d %B %Y')}"
        )
        
        # Add project path info
        customized = customized.replace(
            "**Version**: 1.0",
            f"**Version**: 1.0  \n**Project Path**: {project_path}"
        )
        
        return customized
    
    def add_pattern_to_local_md(self, project_path: str, pattern_name: str, 
                                 pattern_code: str, category: str = "Custom Patterns") -> bool:
        """
        Add a new code pattern to local.md after successful BUILD.
        Updates version and timestamp.
        """
        local_md_path = Path(project_path) / "local.md"
        
        if not local_md_path.exists():
            logger.warning(f"local.md not found at {project_path}")
            return False
        
        try:
            with open(local_md_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Find insertion point (before version history)
            insert_marker = "## 9. VERSION HISTORY"
            
            if insert_marker not in content:
                logger.warning(f"Version history section not found in local.md")
                return False
            
            # Create new pattern section
            new_pattern = f"""
### 8.{len([s for s in content.split('###') if 'Pattern:' in s]) + 4} {pattern_name}

**Category**: {category}

```lua
{pattern_code}
```

"""
            
            # Insert before version history
            updated_content = content.replace(
                insert_marker,
                f"{new_pattern}\n{insert_marker}"
            )
            
            # Update version
            from datetime import datetime
            updated_content = updated_content.replace(
                "**Last Updated**: ",
                f"**Last Updated**: {datetime.now().strftime('%d %B %Y')} (Updated)"
            )
            
            # Write back
            with open(local_md_path, "w", encoding="utf-8") as f:
                f.write(updated_content)
            
            logger.info(f"Added pattern '{pattern_name}' to local.md")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add pattern to local.md: {e}")
            return False