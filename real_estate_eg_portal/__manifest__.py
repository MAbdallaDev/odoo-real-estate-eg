{
    "name": "Real Estate Installments (Egypt): Customer Portal",
    "summary": "Customer portal pages and REST API: available units, reservation "
    "requests, their contracts and installments",
    "version": "19.0.1.3.2",
    "category": "Real Estate",
    # Odoo Apps listing cover; the page is static/description/index.html.
    "images": ["static/description/cover.png"],
    "license": "LGPL-3",
    "author": "Mostafa Abdallah",
    "website": "https://github.com/MAbdallaDev/odoo-real-estate-eg",
    # US-15 (v1.1): customers are Odoo portal users (portal), the business
    # rules live in real_estate_eg.
    "depends": ["real_estate_eg", "portal"],
    "data": [
        "security/ir.model.access.csv",
        "security/ir_rules.xml",
        "views/real_estate_reservation_views.xml",
        # US-17: photos, floor plan, description and plans offered.
        "views/real_estate_image_views.xml",
        # US-16: the customer's pages under /my/real-estate/.
        "views/portal_templates.xml",
    ],
    # v1.1: portal customers, photos, plans and reservations on top of
    # real_estate_eg's demo company (only with demo data).
    "demo": ["demo/real_estate_portal_demo.xml"],
    "assets": {
        "web.assets_frontend": [
            "real_estate_eg_portal/static/src/scss/portal.scss",
            "real_estate_eg_portal/static/src/js/**/*",
            "real_estate_eg_portal/static/src/xml/**/*",
        ],
    },
    "installable": True,
}
