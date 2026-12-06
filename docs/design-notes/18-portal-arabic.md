# 18 — Arabic and right to left (v1.1)

Why Arabic is built the way it is. Spec: BR-68, BR-69. The wording comes from
[`../translation-glossary.md`](../translation-glossary.md).

## Translation files, one per addon

Each addon has `i18n/<addon>.pot` and `i18n/ar.po`: fields, views, menus, selections (unit types,
states), error messages and the wizard for `real_estate_eg`; templates, OWL components, `_t()`
strings, API messages and field labels for `real_estate_eg_portal`. No term is left untranslated.
The contract PDF keeps its own bilingual layout (English left, fixed Arabic right); its English
column is now translated for a customer whose language is Arabic, using the glossary words.

## The browser needs the portal's terms

Odoo sends the browser only the terms of the modules a page declares. The addon lists itself in
`_get_translation_frontend_modules_name()` (`models/ir_http.py`); without that the OWL pages stay in
English in any language. A second trap: Odoo's own `/my` account tiles were found by their English
words in XPath, so once Odoo's view was translated the page crashed with a 500. The XPath now
matches each tile's link, not its words.

## Names a developer types are translatable

A project's name and location, a payment plan's name and a photo's caption are `translate=True`
fields, so the developer types the Arabic name in the backend (language switcher) and a customer
reading in Arabic sees it. The demo projects' descriptions used to be written by Python after the
language files were read, so a database with Arabic showed them in English. They are now fields of
demo records in the XML, and their Arabic is in `ar.po`.

The schedule's line names (Down Payment, Maintenance Deposit) read the translated selection labels,
so the name depends on the language in the context.

## The language the customer chose

Odoo keeps the language a visitor picked in the `frontend_lang` cookie. A customer whose saved
language is Arabic who switched the page to English still saw Arabic, for two reasons: the API
answered in the user's saved language, and the pages asked for their translations without a
language, one shared cached file. The API now answers in the cookie's language and the page writes
`<html lang>` so each language has its own translations. Odoo shows its language selector in the
footer only; customers also get it in the header, next to their user menu, hidden while one
language is active, and the footer one is hidden (with `t-if`: the OCA check refuses
`position="replace"` in a low-priority view).

## Right to left

Odoo makes CSS right to left with the external `rtlcss` program on `PATH`. Where it was missing,
Arabic pages silently showed left to right, and a server started in another shell behaved
differently from one started in this. `make rtlcss` (part of `make setup`) installs it into
`.tools/` with a Linux npm (a Windows npm seen through WSL is refused: its shims do not run), the
Makefile puts `.tools/node_modules/.bin` on `PATH` for every target, and `make run` warns when it
cannot run. `portal.scss` mirrors the pager and Contract arrows in the right-to-left bundle, because
`rtlcss` does not flip icon fonts. In the unit import wizard's help text the file types are wrapped
in `<bdi>` so the dot stays in front of `.csv` in right-to-left text.

## Testing

`test_portal_language.py` checks that the API answers in the chosen language, that the translations
follow it and that the page says its language. The look itself, right to left, is checked in a
browser. The Arabic text went through two review rounds (wording fixes, then a polish of the awkward
sentences); their results are in the glossary and the `ar.po` files.

## Explain-back questions

Answer in your own words in [`../learning-log.md`](../learning-log.md#story-18--arabic-and-right-to-left).

1. Why did a customer who saved Arabic and switched to English still read Arabic, and which two
   places had to change?
2. Why must the addon list itself in `_get_translation_frontend_modules_name()`?
3. Why can the same Arabic project name not live in a plain `Char` field?
