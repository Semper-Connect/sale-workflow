from odoo import api, models
from odoo.osv import expression


class ProjectTask(models.Model):
    _inherit = "project.task"

    @api.model
    def name_search(self, name="", args=None, operator="ilike", limit=100):
        project_ids = self.env.context.get("html_note_project_ids")
        if not project_ids:
            return super().name_search(name, args, operator, limit)

        base_domain = args or []
        project_domain = expression.AND(
            [base_domain, [("project_id", "in", project_ids)]]
        )
        project_results = super().name_search(name, project_domain, operator, limit)
        remaining_limit = (
            max(0, limit - len(project_results)) if limit is not None else None
        )
        if remaining_limit == 0:
            return project_results

        other_domain = expression.AND(
            [base_domain, [("id", "not in", [item[0] for item in project_results])]]
        )
        other_results = super().name_search(
            name, other_domain, operator, remaining_limit
        )
        return project_results + other_results
