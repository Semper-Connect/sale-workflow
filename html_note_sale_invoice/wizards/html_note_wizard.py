from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import is_html_empty


class HtmlNoteWizard(models.TransientModel):
    _name = "html.note.sale.invoice.wizard"
    _description = "Add or edit a formatted note"

    sale_order_id = fields.Many2one("sale.order", readonly=True)
    account_move_id = fields.Many2one("account.move", readonly=True)
    current_partner_id = fields.Many2one(
        "res.partner", default=lambda self: self.env.user.partner_id, readonly=True
    )
    project_ids = fields.Many2many("project.project")
    source_task_id = fields.Many2one(
        "project.task",
        string="Task / To-do source",
        domain="['|', ('project_id', 'in', project_ids), '|', "
        "('user_ids', 'in', [uid]), "
        "('message_follower_ids.partner_id', '=', current_partner_id)]",
        help="Choose a task or To-do assigned to you or followed by you. "
        "Its description is copied into the formatted note.",
    )
    note_html = fields.Html(string="Note", sanitize=True)

    @api.model
    def default_get(self, field_list):
        values = super().default_get(field_list)
        source_task_id = values.get("source_task_id")
        if source_task_id and "note_html" in field_list and not values.get("note_html"):
            source_task = self.env["project.task"].browse(source_task_id).exists()
            values["note_html"] = source_task.description if source_task else False
        return values

    @api.model
    def action_open(self):
        context = dict(self.env.context)
        context.setdefault("dialog_size", "large")
        return {
            "type": "ir.actions.act_window",
            "name": _("Formatted note"),
            "res_model": self._name,
            "view_mode": "form",
            "views": [
                (
                    self.env.ref("html_note_sale_invoice.html_note_wizard_form").id,
                    "form",
                )
            ],
            "target": "new",
            "context": context,
        }

    @api.onchange("source_task_id")
    def _onchange_source_task_id(self):
        if self.source_task_id and self.source_task_id.description:
            self.note_html = self.source_task_id.description

    def _rebind_html_attachments(self, target_document):
        attachments = (
            self.env["ir.attachment"]
            .sudo()
            .search([("res_model", "=", self._name), ("res_id", "=", self.id)])
        )
        if attachments:
            # Keep image uploads after the transient editor record is cleaned up.
            attachments.sudo().write(
                {"res_model": target_document._name, "res_id": target_document.id}
            )

    def action_apply(self):
        self.ensure_one()
        if is_html_empty(self.note_html):
            raise UserError(_("Enter some content for the note."))
        if bool(self.sale_order_id) == bool(self.account_move_id):
            raise UserError(_("Choose either a quotation/order or an invoice."))

        values = {
            "source_task_id": self.source_task_id.id or False,
            "rich_note_html": self.note_html,
        }
        target_document = self.sale_order_id or self.account_move_id
        target_document.write(values)
        self._rebind_html_attachments(target_document)
        return {"type": "ir.actions.act_window_close"}
