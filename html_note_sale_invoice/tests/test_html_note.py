from odoo import Command
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestHtmlSaleNote(TransactionCase):
    def test_html_note_line_position_transfer_and_reports(self):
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

        ordinary_note = self.env["sale.order.line"].create(
            {
                "order_id": order.id,
                "display_type": "line_note",
                "name": "An ordinary plain-text note",
            }
        )
        wizard = self.env["html.note.sale.invoice.wizard"].create(
            {
                "sale_order_id": order.id,
                "project_ids": [Command.set([project.id])],
                "source_task_id": todo.id,
                "note_html": "<p><strong>Formatted</strong> note</p>",
            }
        )
        wizard.action_apply()
        rich_line = order.order_line.filtered("note_html")
        self.assertEqual(len(rich_line), 1)
        self.assertEqual(rich_line.display_type, "line_note")
        self.assertGreater(rich_line.sequence, ordinary_note.sequence)
        self.assertEqual(order.source_task_id, todo)
        self.assertIn("<strong>Formatted</strong>", rich_line.note_html)

        edit_action = order.order_line.action_open_html_note_wizard()
        edit_wizard = (
            self.env["html.note.sale.invoice.wizard"]
            .with_context(**edit_action["context"])
            .create({})
        )
        edit_wizard.note_html = "<p><em>Edited in place</em></p>"
        edit_wizard.action_apply()
        rich_line = order.order_line.filtered("note_html")
        self.assertEqual(len(rich_line), 1)
        self.assertIn("<em>Edited in place</em>", rich_line.note_html)
        rich_line.write({"note_html": todo.description})

        sale_form_view = self.env.ref(
            "html_note_sale_invoice.sale_order_view_form_html_note"
        )
        self.assertIn('string="Note enrichie"', sale_form_view.arch_db)
        self.assertIn('name="note_html"', sale_form_view.arch_db)
        self.assertIn("action_open_html_note_wizard", sale_form_view.arch_db)
        self.assertNotIn("rich_note_html", sale_form_view.arch_db)
        self.assertNotIn("rich_note_preview", sale_form_view.arch_db)

        sale_html, _ = self.env["ir.actions.report"]._render_qweb_html(
            "sale.action_report_saleorder", order.ids
        )
        self.assertIn(b"<strong>Formatted</strong>", sale_html)
        portal_view = self.env.ref(
            "html_note_sale_invoice.sale_order_portal_content_html_note"
        )
        self.assertIn("line.note_html", portal_view.arch_db)

        invoice_values = order._prepare_invoice()
        invoice_values["invoice_line_ids"] = [
            Command.create(rich_line._prepare_invoice_line()),
            Command.create(
                {
                    "display_type": "line_note",
                    "name": "An ordinary invoice note",
                }
            ),
        ]
        invoice = self.env["account.move"].create(invoice_values)
        self.assertEqual(invoice.source_task_id, todo)
        invoice_rich_line = invoice.invoice_line_ids.filtered("note_html")
        self.assertEqual(len(invoice_rich_line), 1)
        self.assertIn("<strong>Formatted</strong>", invoice_rich_line.note_html)

        invoice_form_view = self.env.ref(
            "html_note_sale_invoice.account_move_view_form_html_note"
        )
        self.assertIn('string="Note enrichie"', invoice_form_view.arch_db)
        self.assertIn('name="note_html"', invoice_form_view.arch_db)
        self.assertIn("action_open_html_note_wizard", invoice_form_view.arch_db)
        self.assertNotIn("rich_note_html", invoice_form_view.arch_db)

        invoice_html, _ = self.env["ir.actions.report"]._render_qweb_html(
            "account.account_invoices_without_payment", invoice.ids
        )
        self.assertIn(b"<strong>Formatted</strong>", invoice_html)
