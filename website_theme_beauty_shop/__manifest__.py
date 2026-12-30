{
    "name": "Website Theme Beauty Shop",
    "summary": "Odoo 19 website theme based on the existing theme_beauty_shop assets.",
    "author": "Customto",
    "website": "",
    "category": "Theme",
    "version": "19.0.1.0.0",
    "license": "LGPL-3",
    "depends": ["website"],
    "data": [
        "views/layout.xml",
        "views/pages.xml",
        "views/about.xml",
        "views/contact.xml",
        "views/snippets.xml"
    ],
    "assets": {
        "web.assets_frontend": [
            "website_theme_beauty_shop/static/src/css/style.css",
            "website_theme_beauty_shop/static/src/js/cart.js",
            "website_theme_beauty_shop/static/src/js/checkout.js",
            "website_theme_beauty_shop/static/src/js/product.js",
            "website_theme_beauty_shop/static/src/js/script.js"
        ]
    },
    "installable": True,
    "application": False,
    "auto_install": False
}
