from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import html2plaintext, is_html_empty


class HtmlNoteWizard(models.TransientModel):
    _name = "html.note.sale.invoice.wizard"
    _description = "Add or edit a formatted note"

    sale_order_id = fields.Many2one("sale.order", readonly=True)
    account_move_id = fields.Many2one("account.move", readonly=True)
    sale_order_line_id = fields.Many2one(
        "sale.order.line",
        string="Existing note to edit (optional)",
        domain="[('order_id', '=', sale_order_id), ('display_type', '=', 'line_note')]",
    )
    account_move_line_id = fields.Many2one(
        "account.move.line",
        string="Existing note to edit (optional)",
        domain=(
            "[('move_id', '=', account_move_id), " "('display_type', '=', 'line_note')]"
        ),
    )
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

    @api.onchange("sale_order_line_id")
    def _onchange_sale_order_line_id(self):
        if self.sale_order_line_id:
            self.note_html = self.sale_order_line_id.note_html

    @api.onchange("account_move_line_id")
    def _onchange_account_move_line_id(self):
        if self.account_move_line_id:
            self.note_html = self.account_move_line_id.note_html

    def _rebind_html_attachments(self, target_line):
        attachments = (
            self.env["ir.attachment"]
            .sudo()
            .search([("res_model", "=", self._name), ("res_id", "=", self.id)])
        )
        if attachments:
            # These files were uploaded in this wizard for the note being saved.
            attachments.sudo().write(
                {"res_model": target_line._name, "res_id": target_line.id}
            )

    def action_apply(self):
        self.ensure_one()
        if is_html_empty(self.note_html):
            raise UserError(_("Enter some content for the note."))
        if bool(self.sale_order_id) == bool(self.account_move_id):
            raise UserError(_("Choose either a quotation/order or an invoice."))

        values = {
            "display_type": "line_note",
            "note_html": self.note_html,
            "name": html2plaintext(self.note_html or "").strip() or " ",
        }
        target_line = self.env["sale.order.line"]
        if self.sale_order_id:
            self.sale_order_id.source_task_id = self.source_task_id
            existing_note = self.env["sale.order.line"].search(
                [
                    ("order_id", "=", self.sale_order_id.id),
                    ("display_type", "=", "line_note"),
                    ("note_html", "!=", False),
                ],
                limit=1,
            )
            if self.sale_order_line_id:
                if (
                    self.sale_order_line_id.order_id != self.sale_order_id
                    or self.sale_order_line_id.display_type != "line_note"
                ):
                    raise UserError(
                        _("The selected note does not belong to this order.")
                    )
                if existing_note and existing_note != self.sale_order_line_id:
                    raise UserError(
                        _("Only one formatted note is allowed on an order.")
                    )
                target_line = self.sale_order_line_id
                target_line.write({"note_html": self.note_html})
            elif existing_note:
                target_line = existing_note
                target_line.write({"note_html": self.note_html})
            else:
                values["sequence"] = (
                    max(self.sale_order_id.order_line.mapped("sequence"), default=0)
                    + 10
                )
                target_line = self.env["sale.order.line"].create(
                    {"order_id": self.sale_order_id.id, **values}
                )
        else:
            self.account_move_id.source_task_id = self.source_task_id
            existing_note = self.env["account.move.line"].search(
                [
                    ("move_id", "=", self.account_move_id.id),
                    ("display_type", "=", "line_note"),
                    ("note_html", "!=", False),
                ],
                limit=1,
            )
            if self.account_move_line_id:
                if (
                    self.account_move_line_id.move_id != self.account_move_id
                    or self.account_move_line_id.display_type != "line_note"
                ):
                    raise UserError(
                        _("The selected note does not belong to this invoice.")
                    )
                if existing_note and existing_note != self.account_move_line_id:
                    raise UserError(
                        _("Only one formatted note is allowed on an invoice.")
                    )
                target_line = self.account_move_line_id
                target_line.write({"note_html": self.note_html})
            elif existing_note:
                target_line = existing_note
                target_line.write({"note_html": self.note_html})
            else:
                values["sequence"] = (
                    max(
                        self.account_move_id.invoice_line_ids.mapped("sequence"),
                        default=0,
                    )
                    + 10
                )
                target_line = self.env["account.move.line"].create(
                    {"move_id": self.account_move_id.id, **values}
                )

        self._rebind_html_attachments(target_line)
        return {"type": "ir.actions.act_window_close"}
