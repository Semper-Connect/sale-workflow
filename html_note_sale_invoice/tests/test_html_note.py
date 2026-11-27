from base64 import b64encode

from odoo import Command
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestHtmlSaleNote(TransactionCase):
    def test_html_note_wizard_copy_sanitization_and_reports(self):
        partner = self.env["res.partner"].create({"name": "HTML note test"})
        order = self.env["sale.order"].create({"partner_id": partner.id})
        todo = self.env["project.task"].create(
            {
                "name": "Formatted note source To-do",
                "description": "<p><strong>Formatted</strong> note</p>",
                "user_ids": [Command.link(self.env.user.id)],
            }
        )
        project = self.env["project.project"].create(
            {"name": "Formatted note project", "allow_billable": True}
        )
        order.project_id = project
        project_task = self.env["project.task"].create(
            {
                "name": "Project task source",
                "project_id": project.id,
                "user_ids": [Command.link(self.env.user.id)],
            }
        )
        task_results = (
            self.env["project.task"]
            .with_context(html_note_project_ids=[project.id])
            .name_search(
                "",
                args=[("id", "in", [todo.id, project_task.id])],
                limit=10,
            )
        )
        self.assertEqual(task_results[0][0], project_task.id)

        wizard = self.env["html.note.sale.invoice.wizard"].create(
            {
                "sale_order_id": order.id,
                "project_ids": [(6, 0, [project.id])],
                "source_task_id": todo.id,
            }
        )
        wizard._onchange_source_task_id()
        attachment = self.env["ir.attachment"].create(
            {
                "name": "formatted-note.png",
                "type": "binary",
                "datas": b64encode(b"test-image"),
                "mimetype": "image/png",
                "res_model": wizard._name,
                "res_id": wizard.id,
            }
        )
        wizard.note_html += f'<p><img src="/web/content/{attachment.id}" /></p>'
        wizard.action_apply()
        self.assertEqual(order.source_task_id, todo)
        line = order.order_line.filtered(
            lambda item: item.display_type == "line_note" and item.note_html
        )
        self.env["sale.order.line"].create(
            {
                "order_id": order.id,
                "display_type": "line_note",
                "name": "A normal plain-text note",
            }
        )
        sale_action = order.order_line.action_open_html_note_wizard()
        self.assertEqual(sale_action["res_model"], "html.note.sale.invoice.wizard")
        self.assertEqual(sale_action["context"]["default_sale_order_line_id"], line.id)
        self.assertIn(project.id, sale_action["context"]["default_project_ids"][0][2])

        # html2plaintext preserves emphasis using plain-text markers.
        self.assertIn("Formatted", line.name)
        self.assertEqual(attachment.res_model, "sale.order.line")
        self.assertEqual(attachment.res_id, line.id)
        self.assertIn("<strong>Formatted</strong>", order.rich_note_preview)
        invoice_line_values = line._prepare_invoice_line()
        self.assertEqual(invoice_line_values["display_type"], "line_note")
        self.assertEqual(invoice_line_values["note_html"], line.note_html)

        portal_view = self.env.ref(
            "html_note_sale_invoice.sale_order_portal_content_html_note"
        )
        self.assertIn("line.note_html", portal_view.arch_db)

        portal_view = self.env.ref(
            "html_note_sale_invoice.sale_order_portal_content_html_note"
        )
        self.assertIn("line.note_html", portal_view.arch_db)

        sale_html, _ = self.env["ir.actions.report"]._render_qweb_html(
            "sale.action_report_saleorder", order.ids
        )
        self.assertIn(b"<strong>Formatted</strong>", sale_html)

        invoice_values = order._prepare_invoice()
        invoice_values["invoice_line_ids"] = [Command.create(invoice_line_values)]
        invoice = self.env["account.move"].create(invoice_values)
        self.assertEqual(invoice.source_task_id, todo)
        self.assertIn("<strong>Formatted</strong>", invoice.rich_note_preview)
        invoice_html, _ = self.env["ir.actions.report"]._render_qweb_html(
            "account.account_invoices_without_payment", invoice.ids
        )
        self.assertIn(b"<strong>Formatted</strong>", invoice_html)

        self.env["account.move.line"].create(
            {
                "move_id": invoice.id,
                "display_type": "line_note",
                "name": "A normal plain-text invoice note",
            }
        )
        invoice_action = invoice.invoice_line_ids.action_open_html_note_wizard()
        self.assertEqual(invoice_action["res_model"], "html.note.sale.invoice.wizard")
        self.assertEqual(
            invoice_action["context"]["default_account_move_id"], invoice.id
        )
        self.assertIn(
            project.id,
            invoice_action["context"]["default_project_ids"][0][2],
        )

        invoice_wizard = self.env["html.note.sale.invoice.wizard"].create(
            {
                "account_move_id": invoice.id,
                "source_task_id": todo.id,
                "note_html": "<p><em>Invoice-only</em> note</p>",
            }
        )
        invoice_wizard.action_apply()
        invoice_note = invoice.invoice_line_ids.filtered(
            lambda item: item.display_type == "line_note" and item.note_html
        )[-1]
        self.assertIn("Invoice-only", invoice_note.note_html)
        self.assertIn("Invoice-only", invoice.rich_note_preview)
        self.assertEqual(
            len(invoice.invoice_line_ids.filtered(lambda item: item.note_html)), 1
        )

        edit_sale_wizard = self.env["html.note.sale.invoice.wizard"].create(
            {
                "sale_order_id": order.id,
                "sale_order_line_id": line.id,
                "note_html": "<p>Safe content</p><script>alert('x')</script>",
            }
        )
        edit_sale_wizard.action_apply()
        self.assertNotIn("<script", line.note_html.lower())
        self.assertEqual(line.name, "Safe content")
        self.assertIn("Safe content", order.rich_note_preview)
