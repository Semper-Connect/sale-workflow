# Copyright 2026 Semper-Connect
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from psycopg2 import sql

from odoo import SUPERUSER_ID, api
from odoo.tools import html2plaintext, is_html_empty


def _move_document_note_to_line(
    env, document_model, line_model, lines_field, parent_field
):
    documents = env[document_model].search([("rich_note_html", "!=", False)])
    for document in documents:
        content = document.rich_note_html
        if is_html_empty(content):
            continue
        lines = document[lines_field]
        existing_notes = lines.filtered("note_html")
        values = {
            "display_type": "line_note",
            "name": html2plaintext(content).strip() or " ",
            "note_html": content,
            "sequence": max(lines.mapped("sequence"), default=0) + 10,
        }
        if existing_notes:
            existing_notes[0].write(values)
            existing_notes[1:].unlink()
        else:
            env[line_model].with_context(check_move_validity=False).create(
                {parent_field: document.id, **values}
            )
        env.cr.execute(
            sql.SQL("UPDATE {} SET rich_note_html = NULL WHERE id = %s").format(
                sql.Identifier(document._table)
            ),
            (document.id,),
        )


def migrate(cr, version):
    """Move the rich note from the document field to its reorderable note line."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    _move_document_note_to_line(
        env,
        "sale.order",
        "sale.order.line",
        "order_line",
        "order_id",
    )
    _move_document_note_to_line(
        env,
        "account.move",
        "account.move.line",
        "invoice_line_ids",
        "move_id",
    )
