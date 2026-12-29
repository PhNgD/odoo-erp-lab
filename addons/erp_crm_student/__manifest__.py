{
    "name": "ERP CRM Student",
    "version": "19.0.1.0.0",
    "category": "Sales/CRM",
    "summary": "Quy tac nghiep vu CRM, kiem soat Consent (QT5), AI cham diem & canh bao trung lap",
    "author": "Group odoo-erp-lab",
    "license": "LGPL-3",
    "depends": ["crm", "mail"],
    "data": [
        "security/ir.model.access.csv",
        "security/crm_security.xml",
        "views/menu_views.xml",
        "views/flow3_views.xml",
        "views/flow1_views.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
