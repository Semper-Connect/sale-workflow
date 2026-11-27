# Copyright 2026 Semper-Connect
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from psycopg2 import sql


def _move_legacy_notes(
    cr, document_table, line_table, foreign_key, line_model, document_model
):
    cr.execute(
        sql.SQL(
            """
            SELECT document.id,
                   string_agg(
                       line.note_html, '<br/><br/>' ORDER BY line.sequence, line.id
                   ),
                   array_agg(line.id ORDER BY line.sequence, line.id)
            FROM {document_table} AS document
            JOIN {line_table} AS line ON line.{foreign_key} = document.id
            WHERE line.display_type = 'line_note'
              AND line.note_html IS NOT NULL
              AND btrim(line.note_html) <> ''
              AND (
                  document.rich_note_html IS NULL
                  OR btrim(document.rich_note_html) = ''
              )
            GROUP BY document.id
            """
        ).format(
            document_table=sql.Identifier(document_table),
            line_table=sql.Identifier(line_table),
            foreign_key=sql.Identifier(foreign_key),
        )
    )
    for document_id, rich_note_html, line_ids in cr.fetchall():
        cr.execute(
            sql.SQL(
                """
                UPDATE {document_table}
                SET rich_note_html = %s
                WHERE id = %s
                  AND (rich_note_html IS NULL OR btrim(rich_note_html) = '')
                RETURNING id
                """
            ).format(document_table=sql.Identifier(document_table)),
            (rich_note_html, document_id),
        )
        if not cr.fetchone():
            continue
        # Preserve files uploaded on old note lines, now owned by the document
        # whose rich_note_html field contains their HTML references.
        cr.execute(
            """
            UPDATE ir_attachment
            SET res_model = %s, res_id = %s
            WHERE res_model = %s AND res_id = ANY(%s)
            """,
            (document_model, document_id, line_model, line_ids),
        )
        # The rich content has moved to the document field; remove old custom
        # note lines so they do not appear twice in the PDF or portal.
        cr.execute(
            sql.SQL("DELETE FROM {line_table} WHERE id = ANY(%s)").format(
                line_table=sql.Identifier(line_table)
            ),
            (line_ids,),
        )


def migrate(cr, version):
    """Move existing line-based rich notes onto their document fields."""
    _move_legacy_notes(
        cr,
        "sale_order",
        "sale_order_line",
        "order_id",
        "sale.order.line",
        "sale.order",
    )
    _move_legacy_notes(
        cr,
        "account_move",
        "account_move_line",
        "move_id",
        "account.move.line",
        "account.move",
    )
