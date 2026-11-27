HTML Notes on Sales and Invoices
================================

This addon provides sanitized rich-text content for note lines on quotations,
sales orders, and customer invoices.

Features
--------

* The standard **Add a note** control opens the rich-text editor in a dialog.
* Formatted notes are copied from sales order lines to generated invoice lines.
* Formatted content is rendered in the standard quotation/order and invoice
  QWeb reports.
* The dialog can create a new note or update an existing note on the document.
* The standard plain-text ``name`` remains synchronized for integrations that
  consume the original note description.

Odoo's ``web_editor`` addon is required for the rich-text editor. Odoo sanitizes
stored HTML; unsupported markup, inline styles, and external resources may be
removed or render differently in PDF.
