HTML Notes on Sales and Invoices
================================

This addon provides sanitized rich-text content for note lines on quotations,
sales orders, and customer invoices.

Features
--------

* Adds an HTML field and rich-text editor to note lines while leaving product
  descriptions and section headings unchanged.
* Copies formatted notes from sales order lines to generated invoice lines.
* Renders formatted notes in the standard quotation/order and invoice QWeb
  reports.
* Keeps the standard plain-text ``name`` value synchronized for integrations
  that consume the original note description.

Usage
-----

Add a note line to a quotation/order or draft invoice, then enter the formatted
content in the note's HTML field. Existing plain-text notes remain available as
a fallback. Odoo sanitizes the stored HTML; unsupported markup, inline styles,
and external resources may be removed or render differently in PDF.
