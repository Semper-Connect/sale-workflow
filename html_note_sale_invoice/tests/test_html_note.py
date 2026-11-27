from odoo import Command
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestHtmlSaleNote(TransactionCase):
    def test_document_html_note_task_link_and_reports(self):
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

        order.source_task_id = todo
        order._onchange_source_task_id()
        self.assertEqual(order.source_task_id, todo)
        self.assertIn("<strong>Formatted</strong>", order.rich_note_html)
        self.env["sale.order.line"].create(
            {
                "order_id": order.id,
                "display_type": "line_note",
                "name": "An ordinary plain-text note",
            }
        )

        sale_html, _ = self.env["ir.actions.report"]._render_qweb_html(
            "sale.action_report_saleorder", order.ids
        )
        self.assertIn(b"<strong>Formatted</strong>", sale_html)
        sale_form_view = self.env.ref(
            "html_note_sale_invoice.sale_order_view_form_html_note"
        )
        self.assertIn('name="rich_note_html"', sale_form_view.arch_db)
        self.assertIn('widget="html"', sale_form_view.arch_db)
        self.assertNotIn("rich_note_preview", sale_form_view.arch_db)
        order.write({"rich_note_html": "<p><em>Edited in form</em></p>"})
        self.assertIn("<em>Edited in form</em>", order.rich_note_html)
        order.write({"rich_note_html": todo.description})

        portal_view = self.env.ref(
            "html_note_sale_invoice.sale_order_portal_content_html_note"
        )
        self.assertIn("sale_order.rich_note_html", portal_view.arch_db)
        self.assertEqual(portal_view.arch_db.count('id="document_rich_note"'), 1)

        invoice_values = order._prepare_invoice()
        invoice_values["invoice_line_ids"] = [
            Command.create(
                {
                    "display_type": "line_note",
                    "name": "An ordinary invoice note",
                }
            )
        ]
        invoice = self.env["account.move"].create(invoice_values)
        self.assertEqual(invoice.source_task_id, todo)
        self.assertIn("<strong>Formatted</strong>", invoice.rich_note_html)
        invoice_form_view = self.env.ref(
            "html_note_sale_invoice.account_move_view_form_html_note"
        )
        self.assertIn('name="rich_note_html"', invoice_form_view.arch_db)
        self.assertIn('widget="html"', invoice_form_view.arch_db)
        self.assertNotIn("rich_note_preview", invoice_form_view.arch_db)
        invoice_html, _ = self.env["ir.actions.report"]._render_qweb_html(
            "account.account_invoices_without_payment", invoice.ids
        )
        self.assertIn(b"<strong>Formatted</strong>", invoice_html)
