# Copyright (c) 2022-2026 José Manuel Barroso Galindo <theypsilon@gmail.com>

# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.

# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

# You can download the latest version of this tool from:
# https://github.com/theypsilon/Update_All_MiSTer

# This module is intentionally import-free: the model is a self-contained,
# serializable description of the Settings Screen.


def _crt_warning(target): return {
    "ui": "confirm",
    "header": "CRT WARNING",
    "alert_level": "red",
    "text": [
        "Access this only if you are reading this from an old TV-style CRT right now.",
        "Flat screens, PC CRT monitors and other 24-31 KHz CRTs are not supported.",
        "If you are not sure, go back.",
    ],
    "preselected_action": "Back",
    "actions": [
        {"title": "Continue", "type": "fixed", "fixed": [_crt_direct_video_warning(target)]},
        {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
    ],
}


def _crt_direct_video_warning(target): return {
    "type": "condition",
    "variable": "mister_video_direct_video_warning",
    "true": [{
        "ui": "confirm",
        "header": "DIRECT VIDEO WARNING",
        "alert_level": "red",
        "text": [
            "direct_video=1 is enabled in the active MiSTer config.",
            "Saving a CRT resolution change will remove direct_video=1 and use vga_scaler=1 instead.",
            "Do not continue if you are using a Direct Video HDMI-to-VGA DAC.",
            "Continue only if that matches your setup.",
        ],
        "preselected_action": "Back",
        "actions": [
            {"title": "Continue", "type": "fixed", "fixed": [{"type": "navigate", "target": target}]},
            {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
        ],
    }],
    "false": [{"type": "navigate", "target": target}],
}


_ALL_AJGOWANS_MANUALS_ESTIMATED_BYTES = 22_443_327_488  # 20.9 GB with 128 KB clusters, summed from the published databases on 2026-11-10
_ALL_CHIPSTER6502_ARTWORK_ESTIMATED_BYTES = 3_238_002_688  # Box Art's largest style, box2d, see _ARTWORK_PACKS


def _rounded_up_gb(size_bytes):
    # GB of 1024^3 bytes, like the free space shown next to it.
    hundredths = -(-size_bytes * 100 // 1024 ** 3)
    return f"{hundredths // 100}.{hundredths % 100:02d}"


def _enable_all_artwork_confirm(): return {
    "ui": "confirm",
    "header": "Enable All Box Art DBs?",
    "text": [
        "This will activate all Box Art databases.",
        f"That is a large download, 23,658 images taking up to {_rounded_up_gb(_ALL_CHIPSTER6502_ARTWORK_ESTIMATED_BYTES)} GB.",
        "It will take a while!",
        "Free space on /media/fat: {media_fat_available_space:bytes_to_gb}.",
        "Are you sure you want to continue?",
    ],
    "actions": [
        {"title": "Continue", "type": "fixed", "fixed": [
            {"type": "select_all_chipster6502_artwork_dbs", "action": "toggle"},
            {"type": "navigate", "target": "back"},
        ]},
        {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
    ],
}


def _not_enough_space_for_artwork_warning(): return {
    "ui": "confirm",
    "header": "Not Enough Free Space!",
    "alert_level": "black",
    "text": [
        f"Enabling all Box Art DBs requires 23,658 images taking up to {_rounded_up_gb(_ALL_CHIPSTER6502_ARTWORK_ESTIMATED_BYTES)} GB.",
        "Only {media_fat_available_space:bytes_to_gb} is available on /media/fat.",
        "Installing all Box Art will likely fill up your storage and cause problems.",
        "Free up space or enable only individual Box Art databases instead.",
    ],
    "preselected_action": "Back",
    "actions": [
        {"title": "Continue", "type": "fixed", "fixed": [
            {"type": "select_all_chipster6502_artwork_dbs", "action": "toggle"},
            {"type": "navigate", "target": "back"},
        ]},
        {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
    ],
}


def _try_select_all_chipster6502_artwork_dbs(): return [
    {
        "type": "condition",
        "variable": "chipster6502_artwork_dbs_general_selector",
        "true": [{"type": "select_all_chipster6502_artwork_dbs", "action": "toggle"}],
        "false": [
            {
                "type": "compare_bigger",
                "left": _ALL_CHIPSTER6502_ARTWORK_ESTIMATED_BYTES,
                "right": "media_fat_available_space",
                "target": "artwork_space_fits"
            },
            {
                "type": "condition",
                "variable": "artwork_space_fits",
                "left": [_not_enough_space_for_artwork_warning()],
                "right": [_enable_all_artwork_confirm()],
                "equal": [_not_enough_space_for_artwork_warning()],
            }
        ]
    }
]

def _enable_all_manuals_confirm(): return {
    "ui": "confirm",
    "header": "Enable All Manuals DBs?",
    "text": [
        "This will activate all manuals databases.",
        "That is a large download, 8192 files taking up to 20.9 GB.",
        "It will take hours!",
        "Free space on /media/fat: {media_fat_available_space:bytes_to_gb}.",
        "Are you sure you want to continue?",
    ],
    "actions": [
        {"title": "Continue", "type": "fixed", "fixed": [
            {"type": "select_all_ajgowans_manuals_dbs", "action": "toggle"},
            {"type": "navigate", "target": "back"},
        ]},
        {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
    ],
}


def _not_enough_space_for_manuals_warning(): return {
    "ui": "confirm",
    "header": "Not Enough Free Space!",
    "alert_level": "black",
    "text": [
        "Enabling all manuals DBs requires 8192 files taking up to 20.9 GB.",
        "Only {media_fat_available_space:bytes_to_gb} is available on /media/fat.",
        "Installing all manuals will likely fill up your storage and cause problems.",
        "Free up space or enable only individual manuals instead.",
    ],
    "preselected_action": "Back",
    "actions": [
        {"title": "Continue", "type": "fixed", "fixed": [
            {"type": "select_all_ajgowans_manuals_dbs", "action": "toggle"},
            {"type": "navigate", "target": "back"},
        ]},
        {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
    ],
}


def _try_select_all_ajgowans_manuals_dbs(): return [
    {
        "type": "condition",
        "variable": "ajgowans_manuals_dbs_general_selector",
        "true": [{"type": "select_all_ajgowans_manuals_dbs", "action": "toggle"}],
        "false": [
            {
                "type": "compare_bigger",
                "left": _ALL_AJGOWANS_MANUALS_ESTIMATED_BYTES,
                "right": "media_fat_available_space",
                "target": "manuals_space_fits"
            },
            {
                "type": "condition",
                "variable": "manuals_space_fits",
                "left": [_not_enough_space_for_manuals_warning()],
                "right": [_enable_all_manuals_confirm()],
                "equal": [_not_enough_space_for_manuals_warning()],
            }
        ]
    }
]


def _try_toggle_big_manual_db(target, title, count, size): return [
    {
        "type": "condition",
        "variable": target,
        "true": [
            {"type": "select_all_ajgowans_manuals_dbs", "action": "unapply"},
            {"type": "rotate_variable", "target": target},
        ],
        "false": [{
            "ui": "confirm",
            "header": f"Enable {title}?",
            "text": [
                f"This will activate {title}.",
                f"{count} files taking up to {size}.",
                "It could take more than one hour!",
                "Are you sure you want to continue?",
            ],
            "actions": [
                {"title": "Continue", "type": "fixed", "fixed": [
                    {"type": "select_all_ajgowans_manuals_dbs", "action": "unapply"},
                    {"type": "rotate_variable", "target": target},
                    {"type": "navigate", "target": "back"},
                ]},
                {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
            ],
        }],
    }
]


def _try_toggle_with_user_dependency(
        variable, title, dependency_instructions, enable_effects=(), when_enabled=None, alert_level=None):
    if when_enabled is None:
        when_enabled = [{"type": "navigate", "target": "back"}]

    return [
        {
            "type": "condition",
            "variable": variable,
            "true": [{"type": "rotate_variable", "target": variable}],
            "false": [{
                "ui": "confirm",
                "header": f"Enable {title}?",
                "preselected_action": "No",
                **({"alert_level": alert_level} if alert_level is not None else {}),
                "text": dependency_instructions,
                "actions": [
                    {"title": "Yes", "type": "fixed", "fixed": [
                        {"type": "rotate_variable", "target": variable},
                        *enable_effects,
                        *when_enabled,
                    ]},
                    {"title": "No", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
                ],
            }],
        },
    ]


def _offer_mister_monitor_artwork_dbs(): return _offer_artwork_dbs("MiSTer Monitor", _navigate_back_effects())


def _offer_artwork_dbs(tool_name, when_already_enabled): return [{
    # `when_already_enabled` closes the dialog this is reached from (navigate back), or
    # is empty when reached straight from a menu entry, where back would leave the menu.
    "type": "condition",
    "variable": "chipster6502_artwork_dbs_general_selector",
    "true": when_already_enabled,
    "false": [{
        "ui": "confirm",
        "header": "Enable Game Artwork DBs?",
        "preselected_action": "Yes",
        "text": [
            f"{tool_name} uses Game Artwork DBs to display box art and screenshots.",
            " ",
            "Do you want to choose which artwork databases to enable?",
            " ",
            "Maintainer: chipster6502",
        ],
        "actions": [
            {"title": "Yes", "type": "fixed", "fixed": [
                {"type": "navigate", "target": "game_artwork_db_menu"},
            ]},
            {"title": "No", "type": "fixed", "fixed": [
                {"type": "navigate", "target": "back"},
            ]},
        ],
    }],
}]


def _try_toggle_mrext_with_zaparoo_prompt(): return [
    {
        "type": "condition",
        "variable": "mrext/all",
        "true": [{"type": "rotate_variable", "target": "mrext/all"}],
        "false": [
            {
                "type": "condition",
                "variable": "ZaparooProject/Zaparoo_MiSTer",
                "true": [{"type": "rotate_variable", "target": "mrext/all"}],
                "false": [
                    {"type": "rotate_variable", "target": "mrext/all"},
                    {
                        "ui": "confirm",
                        "header": "Activate Zaparoo?",
                        "preselected_action": "Yes",
                        "text": [
                            "Do you also want to activate Zaparoo?",
                        ],
                        "actions": [
                            {"title": "Yes", "type": "fixed", "fixed": [
                                {"type": "rotate_variable", "target": "ZaparooProject/Zaparoo_MiSTer"},
                                {"type": "navigate", "target": "back"},
                            ]},
                            {"title": "No", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
                        ],
                    },
                ],
            },
        ],
    },
]


def _try_toggle_update_linux_with_main_distribution_notice(): return [
    {
        "type": "condition",
        "variable": "update_linux",
        "true": [{"type": "rotate_variable", "target": "update_linux"}],
        "false": [
            {
                "type": "condition",
                "variable": "main_updater",
                "true": [{"type": "rotate_variable", "target": "update_linux"}],
                "false": [
                    {"type": "rotate_variable", "target": "update_linux"},
                    {
                        "ui": "message",
                        "header": "Linux Updates",
                        "text": [
                            "Linux updates come from the Main Distribution, which is disabled.",
                            "Enable the Main Distribution too to get Linux updates.",
                        ],
                    },
                ],
            },
        ],
    },
]


# Frontends replace the stock menu through `main=` in MiSTer.ini, so only one of them
# can be active at a time: activating one switches the other off.
_ZAPAROO_FRONTEND = {
    "name": "Zaparoo Frontend",
    "db": "ZaparooProject/Zaparoo_MiSTer",
    "variable": "zaparoo_frontend_active",
    "main": "zaparoo/MiSTer_Zaparoo",
    "fork_owner": "Zaparoo",
    # The Zaparoo DB also carries Zaparoo Core (the NFC launcher), so it is managed
    # from Tools & Scripts: the frontend needs it on but never switches it off.
    "db_follows_frontend": False,
    # Its custom menu core can be recorded in lastcore.dat and booted by stock Main.
    "clear_lastcore_on_disable": True,
}
_DEGAUSS_FRONTEND = {
    "name": "Degauss",
    "db": "degauss",
    "variable": "degauss_frontend_active",
    "main": "degauss/MiSTer_Degauss",
    "fork_owner": "Degauss",
    # Degauss is only a frontend, so its DB goes on and off with it.
    "db_follows_frontend": True,
    "clear_lastcore_on_disable": False,
}
_FRONTENDS = [_ZAPAROO_FRONTEND, _DEGAUSS_FRONTEND]


def _try_toggle_zaparoo_frontend(): return [
    {
        "type": "condition",
        "variable": _ZAPAROO_FRONTEND["variable"],
        "true": _deactivate_frontend_effects(_ZAPAROO_FRONTEND, then=_calculate_stock_mister_ui_active_effects()),
        "false": [
            {
                "type": "condition",
                "variable": _ZAPAROO_FRONTEND["db"],
                "true": [_confirm_frontend_activation(_ZAPAROO_FRONTEND, then=_activate_frontend_from_dialog(_ZAPAROO_FRONTEND))],
                "false": [_confirm_frontend_activation(_ZAPAROO_FRONTEND, then=[_confirm_zaparoo_core_installation()])],
            },
        ],
    },
]


def _try_toggle_degauss_frontend(): return [
    {
        "type": "condition",
        "variable": _DEGAUSS_FRONTEND["variable"],
        "true": _deactivate_frontend_effects(_DEGAUSS_FRONTEND, then=_calculate_stock_mister_ui_active_effects()),
        "false": [_confirm_frontend_activation(_DEGAUSS_FRONTEND, then=_activate_frontend_from_dialog(_DEGAUSS_FRONTEND))],
    },
]


def _confirm_frontend_activation(frontend, then): return {
    # Only turning a frontend On asks: it swaps the Main that MiSTer runs, while Off restores the official one.
    "ui": "confirm",
    "header": "WARNING",
    "alert_level": "red",
    "preselected_action": "No",
    "text": [
        f"Your MiSTer firmware will be replaced by a fork managed by {frontend['fork_owner']}.",
        "Switching back to Stock MiSTer UI restores the official firmware.",
        " ",
        f"Saving sets main={frontend['main']} in MiSTer.ini.",
    ],
    "actions": [
        {"title": "Yes", "type": "fixed", "fixed": then},
        {"title": "No", "type": "fixed", "fixed": _navigate_back_effects()},
    ],
}


def _confirm_zaparoo_core_installation(): return {
    "ui": "confirm",
    "header": "Install Zaparoo Core?",
    "preselected_action": "Yes",
    "text": [
        "Zaparoo Frontend requires Zaparoo Core, it will be installed too.",
        " ",
        "Maintainer: wizzo",
    ],
    "actions": [
        {"title": "Yes", "type": "fixed", "fixed": [
            {"type": "set_variable", "target": _ZAPAROO_FRONTEND["db"], "value": "true"},
            *_activate_frontend_from_dialog(_ZAPAROO_FRONTEND),
        ]},
        {"title": "No", "type": "fixed", "fixed": _navigate_back_effects()},
    ],
}


def _activate_frontend_from_dialog(frontend):
    return _activate_frontend_effects(frontend, then=_offer_artwork_dbs(frontend["name"], _navigate_back_effects()))


def _try_toggle_zaparoo_database(): return [
    {
        "type": "condition",
        "variable": _ZAPAROO_FRONTEND["db"],
        "true": [
            # Zaparoo Frontend requires Zaparoo, so it goes off with it.
            {
                "type": "condition",
                "variable": _ZAPAROO_FRONTEND["variable"],
                "true": [
                    {"type": "set_variable", "target": _ZAPAROO_FRONTEND["db"], "value": "false"},
                    *_deactivate_frontend_effects(_ZAPAROO_FRONTEND, then=_calculate_stock_mister_ui_active_effects()),
                ],
                "false": [{"type": "set_variable", "target": _ZAPAROO_FRONTEND["db"], "value": "false"}],
            },
        ],
        "false": [{"type": "set_variable", "target": _ZAPAROO_FRONTEND["db"], "value": "true"}],
    },
]


def _frontend_add_effect(frontend): return {
    "type": "mister_ini_add", "variable": frontend["variable"],
    "target": {"mister": {"main": frontend["main"]}},
}


def _frontend_del_effect(frontend, immediate=False):
    # Frontend off: strip the stale entry from both sections (it affects
    # firmware/menu loading, so it must not linger).
    effect = {
        "type": "mister_ini_del", "variable": frontend["variable"],
        "target": {
            "mister": {"main": frontend["main"]},
            "menu": {"main": frontend["main"]},
        },
    }
    if immediate:
        effect["immediate"] = True
    return effect


def _activate_frontend_effects(frontend, then=()): return _switching_off_other_frontends(frontend, [
    *_frontend_db_effects(frontend, "true"),
    {"type": "set_variable", "target": frontend["variable"], "value": "true"},
    _frontend_add_effect(frontend),
    {"type": "set_variable", "target": "stock_mister_ui_active", "value": "false"},
    *then,
])


def _deactivate_frontend_effects(frontend, then): return [
    {"type": "set_variable", "target": frontend["variable"], "value": "false"},
    _frontend_del_effect(frontend),
    *_frontend_db_effects(frontend, "false"),
    *then,
]


def _uninstall_frontend_cleanup_effects(frontend, then): return [
    {"type": "set_variable", "target": frontend["variable"], "value": "false"},
    _frontend_del_effect(frontend, immediate=True),
    *_calculate_stock_mister_ui_active_effects(then),
]


def _select_stock_mister_ui(): return _switching_off_frontends(_FRONTENDS, [
    {"type": "set_variable", "target": "stock_mister_ui_active", "value": "true"},
])


def _calculate_stock_mister_ui_active_effects(then=()):
    chain = [{"type": "set_variable", "target": "stock_mister_ui_active", "value": "true"}, *then]
    for frontend in reversed(_FRONTENDS):
        chain = [{
            "type": "condition",
            "variable": frontend["variable"],
            "true": [{"type": "set_variable", "target": "stock_mister_ui_active", "value": "false"}, *then],
            "false": chain,
        }]
    return chain


def frontends():
    """The frontends the settings screen seeds from MiSTer.ini and keeps mutually exclusive."""
    return [dict(frontend) for frontend in _FRONTENDS]


def frontend_needs_lastcore_cleanup(variable):
    return any(frontend['variable'] == variable and frontend['clear_lastcore_on_disable'] for frontend in _FRONTENDS)


def _frontend_db_effects(frontend, value): return (
    [{"type": "set_variable", "target": frontend["db"], "value": value}] if frontend["db_follows_frontend"] else []
)


def _switching_off_frontends(frontends_to_switch_off, then):
    # A condition ends its effect chain and continues with the chosen branch, so the
    # continuation has to live inside both branches.
    chain = then
    for frontend in reversed(list(frontends_to_switch_off)):
        chain = [{
            "type": "condition",
            "variable": frontend["variable"],
            "true": _deactivate_frontend_effects(frontend, then=chain),
            "false": chain,
        }]
    return chain


def _switching_off_other_frontends(frontend, then):
    return _switching_off_frontends([f for f in _FRONTENDS if f is not frontend], then)


def _navigate_back_effects(): return [{"type": "navigate", "target": "back"}]


def _set(target, value): return {"type": "set_variable", "target": target, "value": value}


def _rotate_coin_op_collection_releases(): return [{
    "type": "condition", "variable": "coin_op_collection_releases_auto",
    "true": [_set("coin_op_collection_releases_auto", "false"), _set("coin_op_collection_releases", "public")],
    "false": [{
        "type": "condition", "variable": "coin_op_collection_releases",
        "public": [_set("coin_op_collection_releases", "beta")],
        "beta": [_set("coin_op_collection_releases", "alpha")],
        "alpha": [
            _set("coin_op_collection_releases_auto", "true"),
            {
                "type": "condition", "variable": "retroaccount_coin_op_benefit_releases",
                "public": [_set("coin_op_collection_releases", "public")],
                "beta": [_set("coin_op_collection_releases", "beta")],
                "alpha": [_set("coin_op_collection_releases", "alpha")],
            },
        ],
    }],
}]


def _rotate_jt_private_releases(): return [{
    "type": "condition", "variable": "jtcores_private_releases_auto",
    "true": [_set("jtcores_private_releases_auto", "false"), _set("download_beta_cores", "false")],
    "false": [{
        "type": "condition", "variable": "download_beta_cores",
        "false": [_set("download_beta_cores", "true")],
        "true": [
            _set("jtcores_private_releases_auto", "true"),
            {
                "type": "condition", "variable": "retroaccount_jtbeta_benefit_active",
                "false": [_set("download_beta_cores", "false")],
                "true": [_set("download_beta_cores", "true")],
            },
        ],
    }],
}]


def _coin_op_collection_info(): return [{
    "ui": "message",
    "header": "Coin-Op Collection",
    "text": [
        "Public releases are available to everybody.",
        "Beta and Alpha releases only work for Coin-Op Collection Patreon supporters.",
        "Alpha also includes the Beta releases.",
        " ",
        "Auto follows the Coin-Op benefit of your RetroAccount.",
        " ",
        "Check patreon.com/atrac17",
    ],
}]


def _jtcores_info(): return [{
    "ui": "message",
    "header": "JTCORES for MiSTer",
    "text": [
        "Public releases are available to everybody.",
        "Private releases only work for JOTEGO Patreon supporters.",
        " ",
        "Auto follows the JOTEGO benefit of your RetroAccount.",
        " ",
        "Check patreon.com/jotego",
    ],
}]


def _try_toggle_retroachievements_db(): return [
    {"type": "retroachievements_db_toggle"},
    {"type": "mister_ini_add", "variable": "theypsilon/RetroAchievementsDB_MiSTer",
     "target": {"RA_*": {"main": "MiSTer_RA"}}},
    {
        "type": "condition",
        "variable": "retroachievements_cfg_status",
        "ok": [],
        "installed": [_retroachievements_cfg_installed_message()],
        "missing_credentials": [_retroachievements_cfg_missing_credentials_message()],
        "install_failed": [_retroachievements_cfg_install_failed_message()],
    },
]


def _any_database_installed(db_ids): return {"type": "any_database_installed", "db_ids": list(db_ids)}


def _any_database_configured_or_installed(db_ids): return {"type": "any_database_configured_or_installed", "db_ids": list(db_ids)}


def _uninstall_db_action(db_ids, title, text, success_effects, on_success): return {
    "if": _any_database_installed(db_ids),
    "chain": [{
        "ui": "confirm",
        "header": f"Uninstall {title}?",
        "preselected_action": "No",
        "text": text,
        "actions": [
            {"title": "Yes", "type": "fixed", "fixed": [
                {
                    "ui": "uninstall_db",
                    "db_ids": db_ids,
                    "title": title,
                    "on_success": [
                        *success_effects,
                        *(on_success(_navigate_back_effects()) if on_success is not None else _navigate_back_effects()),
                    ],
                },
            ]},
            {"title": "No", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
        ],
    }],
}


def uninstall_db_action(variable, db_id, title, on_success=None):
    # on_success(then) builds a complete follow-up chain, placing then inside any
    # conditions. It runs while building the model; the generated on_success is an effect list.
    return _uninstall_db_action(
        [db_id],
        title,
        [
            "This will uninstall the database:",
            f"[{db_id}]",
            " ",
            "All its files will be deleted from your system.",
            "Do you really want to uninstall it?",
        ],
        [
            {"type": "set_variable", "target": variable, "value": "false"},
        ],
        on_success,
    )


def uninstall_db_action_for_id(db_id, title, on_success=None):
    return uninstall_db_action(db_id, db_id, title, on_success)



def uninstall_db_action_manuals(db_ids, title, on_success=None):
    return _uninstall_db_action(
        db_ids,
        title,
        [
            f"This will uninstall {len(db_ids)} manuals databases.",
            " ",
            "All their contents will be deleted from your system.",
            "Do you really want to uninstall them?",
        ],
        [
            *[{"type": "set_variable", "target": db_id, "value": "false"} for db_id in db_ids],
        ],
        on_success,
    )


def uninstall_db_action_artwork(db_ids, title, on_success=None):
    return _uninstall_db_action(
        db_ids,
        title,
        [
            f"This will uninstall {len(db_ids)} artwork databases.",
            " ",
            "All their contents will be deleted from your system.",
            "Do you really want to uninstall them?",
        ],
        [
            *[{"type": "set_variable", "target": db_id, "value": "false"} for db_id in db_ids],
        ],
        on_success,
    )


def _manual_db_actions(db_id, title, ok=None):
    if ok is None:
        ok = [
            {"type": "select_all_ajgowans_manuals_dbs", "action": "unapply"},
            {"type": "rotate_variable", "target": db_id},
        ]

    return {
        "uninstall": uninstall_db_action_for_id(
            db_id,
            title,
            on_success=lambda then: [{"type": "select_all_ajgowans_manuals_dbs", "action": "unapply"}, *then],
        ),
        "ok": ok,
    }


def _manual_db_variables(): return {
    "ajgowans/manualsdb-3do": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-arcadia2001": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-atari2600": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-atari5200": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-atari7800": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-atarilynx": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-atarixegs": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-avision": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-ballyastrocade": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-bbcbridge": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-cdi": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-channelf": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-colecovision": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-creativision": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-fds": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-gameandwatch": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-gameboy": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-gamegear": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-gamedotcom": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-gba": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-gbc": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-intellivision": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-jaguar": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-jaguarcd": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-lcdhandhelds": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-loopy": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-megadrive": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-n64": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-neogeoaes": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-neogeocd": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-nes": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-ngp": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-ngpc": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-odyssey2": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-pocketstation": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-pokemonmini": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-psx": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-pyuutajr": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-rcastudio": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-sega32x": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-segacd": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-segasaturn": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-segasg1000": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-sms": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-snes": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-superacan": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-supervision": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-turbografx16": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-turbografxcd": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-vc4000": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-vectrex": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-virtualboy": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
    "ajgowans/manualsdb-wonderswanc": {"group": ["separate_db", "manuals"], "default": "false", "values": ["false", "true"]},
}


# Published image counts from MiSTer_artwork_pack/PACK_FORMAT.md, checked against the
# published databases on 2026-12-07.
# The IDs and URL derivation are stable; these display-only counts are a snapshot.
_ARTWORK_DATABASES = (
    # (Box Art db_id, system, Box Art images, Screenshots images, Title Screens images)
    ("chipster6502/artworkdb-3do", "3DO", 316, 290, 297),
    ("chipster6502/artworkdb-atari5200", "Atari 5200", 95, 95, 95),
    ("chipster6502/artworkdb-atari7800", "Atari 7800", 66, 66, 66),
    ("chipster6502/artworkdb-amigacd32", "Amiga CD32", 149, 149, 149),
    ("chipster6502/artworkdb-arcade", "Arcade", 4619, 4585, 4541),
    ("chipster6502/artworkdb-atari2600", "Atari 2600", 595, 574, 597),
    ("chipster6502/artworkdb-atarilynx", "Atari Lynx", 88, 88, 87),
    ("chipster6502/artworkdb-cd-i", "CD-i", 160, 148, 139),
    ("chipster6502/artworkdb-coleco", "Coleco", 165, 165, 165),
    ("chipster6502/artworkdb-fds", "FDS", 202, 200, 200),
    ("chipster6502/artworkdb-gameboy", "Game Boy", 1035, 1031, 1050),
    ("chipster6502/artworkdb-gba", "GBA", 1634, 1633, 1627),
    ("chipster6502/artworkdb-gbc", "Game Boy Color", 958, 957, 958),
    ("chipster6502/artworkdb-gamegear", "Game Gear", 382, 382, 382),
    ("chipster6502/artworkdb-genesis", "Genesis", 1012, 1005, 1008),
    ("chipster6502/artworkdb-intellivision", "Intellivision", 153, 153, 153),
    ("chipster6502/artworkdb-jaguar", "Jaguar", 56, 56, 56),
    ("chipster6502/artworkdb-megacd", "Mega CD", 246, 211, 217),
    ("chipster6502/artworkdb-n64", "N64", 409, 409, 408),
    ("chipster6502/artworkdb-neogeo", "Neo Geo", 171, 171, 171),
    ("chipster6502/artworkdb-nes", "NES", 1424, 1421, 1422),
    ("chipster6502/artworkdb-neogeo-cd", "Neo Geo CD", 97, 96, 96),
    ("chipster6502/artworkdb-neogeopocket", "Neo Geo Pocket", 10, 10, 10),
    ("chipster6502/artworkdb-neogeopocket-color", "Neo Geo Pocket Color", 75, 75, 75),
    ("chipster6502/artworkdb-odyssey2", "Odyssey 2", 83, 83, 25),
    ("chipster6502/artworkdb-psx", "PSX", 4867, 4135, 4730),
    ("chipster6502/artworkdb-s32x", "Sega 32X", 40, 40, 40),
    ("chipster6502/artworkdb-sg-1000", "SG-1000", 73, 73, 73),
    ("chipster6502/artworkdb-sms", "SMS", 343, 342, 343),
    ("chipster6502/artworkdb-snes", "SNES", 1802, 1798, 1800),
    ("chipster6502/artworkdb-satellaview", "Satellaview", 149, 149, 144),
    ("chipster6502/artworkdb-saturn", "Saturn", 1219, 1128, 1129),
    ("chipster6502/artworkdb-supergrafx", "SuperGrafx", 5, 5, 5),
    ("chipster6502/artworkdb-tgfx16", "TurboGrafx-16", 301, 297, 298),
    ("chipster6502/artworkdb-tgfx16-cd", "TurboGrafx-CD", 396, 379, 385),
    ("chipster6502/artworkdb-vectrex", "Vectrex", 34, 34, 34),
    ("chipster6502/artworkdb-virtualboy", "Virtual Boy", 27, 27, 27),
    ("chipster6502/artworkdb-wonderswan", "WonderSwan", 111, 111, 111),
    ("chipster6502/artworkdb-wonderswancolor", "WonderSwan Color", 91, 91, 91),
)

_ARTWORK_STYLES = (
    ('box2d', '2D Boxes'),
    ('box3d', '3D Boxes'),
    ('mixrbv2', 'Box + Screenshot'),
)


def _artwork_style_variable(db_id):
    return f'{db_id}_style'


def _artwork_db_variables(): return {
    db_id: {"group": ["separate_db", "artwork"], "default": "false", "values": ["false", "true"]}
    for db_id, _title, *_images in _ARTWORK_DATABASES
}


def _artwork_style_variables(): return {
    _artwork_style_variable(db_id): {
        "group": "artwork_style",
        "default": "box2d",
        "values": [style for style, _label in _ARTWORK_STYLES],
    }
    for db_id, _title, *_images in _ARTWORK_DATABASES
}


def _artwork_style_picker(db_id, title):
    style_variable = _artwork_style_variable(db_id)
    return {
        "ui": "menu",
        "header": f"{title} Artwork Style",
        "text": [f"Current: {{{style_variable}:artwork_style}}", "Choose the artwork used for this database."],
        "hotkeys": [{"keys": [27], "action": [{"type": "navigate", "target": "back"}]}],
        "actions": [
            {"title": "Select", "type": "symbol", "symbol": "ok"},
            {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
        ],
        "entries": [
            {
                "title": "# Enabled",
                "description": f"{{{db_id}:enabled}} Include {title} artwork",
                "actions": {"ok": [
                    {"type": "rotate_variable", "target": db_id},
                    {"type": "select_all_chipster6502_artwork_dbs", "action": "unapply"},
                ]},
            },
            {},
            *[
                {
                    "title": f"# {label}",
                    "description": f"Use {label} for {title}",
                    "actions": {"ok": [
                        {
                            "type": "set_chipster6502_artwork_db_style",
                            "target": style_variable,
                            "style": style,
                        },
                        {"type": "navigate", "target": "back"},
                    ]},
                }
                for style, label in _ARTWORK_STYLES
            ],
        ],
    }


def _apply_artwork_style_confirm(style, label): return {
    "type": "condition",
    "variable": "chipster6502_artwork_has_selected_dbs",
    "true": [{
        "ui": "confirm",
        "header": f"Apply {label}?",
        "text": [
            f"This will use {label} for all enabled artwork databases.",
            "Changing artwork style may replace existing images and require a large download.",
            "Disabled databases keep their individual style.",
            "Do you want to continue?",
        ],
        "actions": [
            {"title": "Continue", "type": "fixed", "fixed": [
                {"type": "apply_chipster6502_artwork_style_to_selected", "style": style},
                {"type": "navigate", "target": "back"},
            ]},
            {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
        ],
    }],
    "false": [{
        "ui": "message",
        "header": "No Artwork DBs Selected",
        "text": ["Enable at least one artwork database before applying a style."],
    }],
}


def _artwork_bulk_style_picker(): return {
    "ui": "menu",
    "header": "Style for Selected Artwork DBs",
    "text": [
        "Apply one style to every enabled artwork database.",
        "You can still override individual databases afterward.",
        "Default for untouched databases: {chipster6502_artwork_default_style:artwork_style}.",
    ],
    "hotkeys": [{"keys": [27], "action": [{"type": "navigate", "target": "back"}]}],
    "actions": [
        {"title": "Select", "type": "symbol", "symbol": "ok"},
        {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
    ],
    "entries": [
        {
            "title": f"# {label}",
            "description": f"Apply {label} to all enabled artwork DBs",
            "actions": {"ok": [_apply_artwork_style_confirm(style, label)]},
        }
        for style, label in _ARTWORK_STYLES
    ],
}


def _artwork_db_actions(db_id, title): return {
    "uninstall": uninstall_db_action_for_id(
        db_id,
        f"{title} Artwork",
        on_success=lambda then: [{"type": "select_all_chipster6502_artwork_dbs", "action": "unapply"}, *then],
    ),
    "ok": [_artwork_style_picker(db_id, title)],
    "toggle": [
        {"type": "rotate_variable", "target": db_id},
        {"type": "select_all_chipster6502_artwork_dbs", "action": "unapply"},
    ],
}


def _artwork_db_entries(): return [
    {
        "title": f"# {title}",
        "description": f"{{{db_id}:enabled}} {{{_artwork_style_variable(db_id)}:artwork_style}} | {images} images",
        "actions": _artwork_db_actions(db_id, title),
    }
    for db_id, title, images, _screenshots, _titles in _ARTWORK_DATABASES
]


# installed_bytes is what each full pack takes with 128 KB clusters, summed from its published databases on 2026-10-05.
_ARTWORK_PACKS = {
    "screenshots": {
        "title": "Screenshots", "description": "In-game screenshots of each game.", "folder": "Screenshots",
        "installed_bytes": 3_565_682_688,
    },
    "titles": {
        "title": "Title Screens", "description": "Title screen images of each game.", "folder": "Titles",
        "installed_bytes": 3_639_738_368,
    },
}


def _artwork_pack_rows(pack):
    for db_id, title, _boxes, screenshots, titles in _ARTWORK_DATABASES:
        yield f"{db_id}-{pack}", title, {"screenshots": screenshots, "titles": titles}[pack]


def _artwork_pack_images(pack):
    return sum(images for _db_id, _title, images in _artwork_pack_rows(pack))


def _artwork_pack_selector(pack):
    return f"chipster6502_artwork_{pack}_dbs_general_selector"


def _artwork_pack_unapply(pack):
    return {"type": "select_all_chipster6502_artwork_pack_dbs", "pack": pack, "action": "unapply"}


def _artwork_pack_db_variables(pack): return {
    db_id: {"group": ["separate_db", f"artwork_{pack}"], "default": "false", "values": ["false", "true"]}
    for db_id, _title, _images in _artwork_pack_rows(pack)
}


def _enable_all_artwork_pack_confirm(pack):
    title = _ARTWORK_PACKS[pack]["title"]
    return {
        "ui": "confirm",
        "header": f"Enable All {title} DBs?",
        "text": [
            f"This will activate all {title} databases.",
            f"That is a large download, {_artwork_pack_images(pack):,} images taking up to {_rounded_up_gb(_ARTWORK_PACKS[pack]['installed_bytes'])} GB.",
            "It will take a while!",
            "Free space on /media/fat: {media_fat_available_space:bytes_to_gb}.",
            "Are you sure you want to continue?",
        ],
        "actions": [
            {"title": "Continue", "type": "fixed", "fixed": [
                {"type": "select_all_chipster6502_artwork_pack_dbs", "pack": pack, "action": "toggle"},
                {"type": "navigate", "target": "back"},
            ]},
            {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
        ],
    }


def _not_enough_space_for_artwork_pack_warning(pack):
    title = _ARTWORK_PACKS[pack]["title"]
    return {
        "ui": "confirm",
        "header": "Not Enough Free Space!",
        "alert_level": "black",
        "text": [
            f"Enabling all {title} DBs requires {_artwork_pack_images(pack):,} images taking up to {_rounded_up_gb(_ARTWORK_PACKS[pack]['installed_bytes'])} GB.",
            "Only {media_fat_available_space:bytes_to_gb} is available on /media/fat.",
            f"Installing all {title} will likely fill up your storage and cause problems.",
            f"Free up space or enable only individual {title} databases instead.",
        ],
        "preselected_action": "Back",
        "actions": [
            {"title": "Continue", "type": "fixed", "fixed": [
                {"type": "select_all_chipster6502_artwork_pack_dbs", "pack": pack, "action": "toggle"},
                {"type": "navigate", "target": "back"},
            ]},
            {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
        ],
    }


def _try_select_all_chipster6502_artwork_pack_dbs(pack): return [
    {
        "type": "condition",
        "variable": _artwork_pack_selector(pack),
        "true": [{"type": "select_all_chipster6502_artwork_pack_dbs", "pack": pack, "action": "toggle"}],
        "false": [
            {
                "type": "compare_bigger",
                "left": _ARTWORK_PACKS[pack]["installed_bytes"],
                "right": "media_fat_available_space",
                "target": "artwork_space_fits"
            },
            {
                "type": "condition",
                "variable": "artwork_space_fits",
                "left": [_not_enough_space_for_artwork_pack_warning(pack)],
                "right": [_enable_all_artwork_pack_confirm(pack)],
                "equal": [_not_enough_space_for_artwork_pack_warning(pack)],
            }
        ]
    }
]


def _artwork_kinds_images():
    box_art_images = sum(boxes for _db_id, _title, boxes, _screenshots, _titles in _ARTWORK_DATABASES)
    return box_art_images + sum(_artwork_pack_images(pack) for pack in _ARTWORK_PACKS)


def _artwork_kinds_installed_bytes():
    return _ALL_CHIPSTER6502_ARTWORK_ESTIMATED_BYTES + sum(pack["installed_bytes"] for pack in _ARTWORK_PACKS.values())


def _enable_all_artwork_kinds_confirm(): return {
    "ui": "confirm",
    "header": "Enable All Game Artwork DBs?",
    "text": [
        "This will activate all Box Art, Screenshots and Title Screens databases.",
        f"That is a large download, {_artwork_kinds_images():,} images taking up to {_rounded_up_gb(_artwork_kinds_installed_bytes())} GB.",
        "It will take a while!",
        "Free space on /media/fat: {media_fat_available_space:bytes_to_gb}.",
        "Are you sure you want to continue?",
    ],
    "actions": [
        {"title": "Continue", "type": "fixed", "fixed": [
            {"type": "select_all_chipster6502_artwork_kinds", "action": "toggle"},
            {"type": "navigate", "target": "back"},
        ]},
        {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
    ],
}


def _not_enough_space_for_artwork_kinds_warning(): return {
    "ui": "confirm",
    "header": "Not Enough Free Space!",
    "alert_level": "black",
    "text": [
        f"Enabling all Game Artwork DBs requires {_artwork_kinds_images():,} images taking up to {_rounded_up_gb(_artwork_kinds_installed_bytes())} GB.",
        "Only {media_fat_available_space:bytes_to_gb} is available on /media/fat.",
        "Installing all Game Artwork will likely fill up your storage and cause problems.",
        "Free up space or enable only some of them instead.",
    ],
    "preselected_action": "Back",
    "actions": [
        {"title": "Continue", "type": "fixed", "fixed": [
            {"type": "select_all_chipster6502_artwork_kinds", "action": "toggle"},
            {"type": "navigate", "target": "back"},
        ]},
        {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
    ],
}


def _try_select_all_chipster6502_artwork_kinds(): return [
    {
        "type": "condition",
        "variable": "chipster6502_artwork_kinds_general_selector",
        "true": [{"type": "select_all_chipster6502_artwork_kinds", "action": "toggle"}],
        "false": [
            {
                "type": "compare_bigger",
                "left": _artwork_kinds_installed_bytes(),
                "right": "media_fat_available_space",
                "target": "artwork_space_fits"
            },
            {
                "type": "condition",
                "variable": "artwork_space_fits",
                "left": [_not_enough_space_for_artwork_kinds_warning()],
                "right": [_enable_all_artwork_kinds_confirm()],
                "equal": [_not_enough_space_for_artwork_kinds_warning()],
            }
        ]
    }
]


def _artwork_pack_db_entries(pack): return [
    {
        "title": f"# {title}",
        "description": f"{{{db_id}:enabled}} {images} images",
        "actions": {
            "uninstall": uninstall_db_action_for_id(
                db_id,
                f"{title} {_ARTWORK_PACKS[pack]['title']}",
                on_success=lambda then: [_artwork_pack_unapply(pack), *then],
            ),
            "ok": [{"type": "rotate_variable", "target": db_id}, _artwork_pack_unapply(pack)],
            "toggle": [{"type": "rotate_variable", "target": db_id}, _artwork_pack_unapply(pack)],
        },
    }
    for db_id, title, images in _artwork_pack_rows(pack)
]


def _artwork_pack_menu(pack):
    title = _ARTWORK_PACKS[pack]["title"]
    selector = _artwork_pack_selector(pack)
    db_variables = _artwork_pack_db_variables(pack)
    return {
        "type": "dialog_sub_menu_toggle",
        "header": title,
        "text": [
            _ARTWORK_PACKS[pack]["description"],
            f"Installed in docs/<SYSTEM>/{_ARTWORK_PACKS[pack]['folder']}/.",
        ],
        "formatters": {
            "artwork_pack_selector_title": {
                "false": "Select All",
                "true": "Select None",
            },
            "select_all_artwork_pack_toggle": {
                "false": "",
                "true": "All Selected. ",
            },
        },
        "variables": {
            selector: {"group": "store", "default": "false", "values": ["false", "true"]},
            **db_variables,
        },
        "entries": [
            {
                "title": f" {{{selector}:artwork_pack_selector_title}}",
                "description": f"{{{selector}:select_all_artwork_pack_toggle}}{_artwork_pack_images(pack)} images | {_rounded_up_gb(_ARTWORK_PACKS[pack]['installed_bytes'])}GB total",
                "actions": {
                    "uninstall_all": uninstall_db_action_artwork(
                        list(db_variables),
                        f"All {title} Databases",
                        on_success=lambda then: [_artwork_pack_unapply(pack), *then],
                    ),
                    "ok": _try_select_all_chipster6502_artwork_pack_dbs(pack),
                }
            },
            {},
            *_artwork_pack_db_entries(pack),
        ]
    }


def _retroachievements_cfg_installed_message(): return {
    "ui": "message",
    "header": "RetroAchievements Setup",
    "text": [
        "retroachievements.cfg has also been created in the root of your SD card.",
        " ",
        "Before playing, open it and set username= and password= to your own RetroAchievements.org account.",
        "It ships with a sample username, so replace it with yours.",
    ],
}


def _retroachievements_cfg_missing_credentials_message(): return {
    "ui": "message",
    "header": "RetroAchievements Setup",
    "text": [
        "retroachievements.cfg was found in the root of your SD card, but the password is still blank.",
        " ",
        "Set username= and password= to your own RetroAchievements.org account before using these cores.",
        "It ships with a sample username, so replace it with yours.",
    ],
}


def _retroachievements_cfg_install_failed_message(): return {
    "ui": "message",
    "header": "RetroAchievements Setup",
    "text": [
        "retroachievements.cfg could not be created automatically.",
        " ",
        "Turning this database off and on again retries the download.",
        "You can also create the file in the root of your SD card, with username= and password= from your RetroAchievements.org account.",
    ],
}


def _manuals_early_access_notice(target): return {
    "ui": "message",
    "header": "Manuals on MiSTer",
    "text": [
        "Manuals on MiSTer should still be considered an early access feature.",
        "There are still rough edges, including a viewer that needs improvement.",
        "Manuals DBs are also fairly large and download many files.",
        "That means installs will take more time when they are enabled.",
    ],
    "effects": [{"type": "navigate", "target": target}],
}


def _dinierto_gba_borders_removed_advisory(done, again, later): return [{
    "ui": "confirm",
    "header": "GBA Borders database removed",
    "text": [
        "The Dinierto GBA Borders database is no longer part of Update All.",
        " ",
        "It installs borders in games/GBA/Borders/, but the GBA core that Update All installs does not use them. Only the accuracy builds of that core do, find them at GitHub if you want to manually install them.",
        " ",
        "Uninstall deletes all its files from your system. You can also uninstall it later from the Database Manager of the System Options menu.",
    ],
    "preselected_action": "Uninstall",
    "actions": [
        {"title": "Uninstall", "type": "fixed", "fixed": [{
            "ui": "uninstall_db",
            "db_ids": ["Dinierto/MiSTer-GBA-Borders"],
            "title": "Dinierto GBA Borders",
            "on_success": again,
            "on_failure": again,
        }]},
        {"title": "Keep", "type": "fixed", "fixed": done},
        {"title": "Decide later", "type": "fixed", "fixed": later},
    ],
}]


# Advisories tell the user, before the main menu, about something on their system that they may
# want to do something about, such as a database that is out of the catalog.
#
# Every time the Settings Screen is opened, each advisory here whose "if" holds gets its turn, in
# this order, until the user closes it for good. AdvisoriesService remembers in update_all.json the
# "id" of the ones the user closed, so an id never changes and is never used again: an advisory is
# retired by deleting it.
#
# "if" is required, since an advisory is always about some users. It is a condition, like the "if"
# of an action of a menu. Nothing is remembered while it does not hold, so the advisory shows the
# first time it does.
#
# "screen" builds the turn of the advisory, a chain of effects that has to open a screen, since the
# section shows nothing itself. It gets the three chains a turn ends with, for the screens that it
# opens: `done` closes the advisory for good, `later` leaves it until the next time the Settings
# Screen is opened, and `again` asks its "if" once more right away, starting its turn over if it
# still holds. Coming back from a menu the turn sends the user to does as `again`.
#
# `done` is for the user who leaves things as they are. What takes away the reason for the advisory,
# such as uninstalling its database, ends with `again`: its "if" stops holding then, so it stops
# showing by itself, and it shows again if the reason ever comes back.
#
# An advisory asking for a decision has to offer `later`, so that nobody gets forced into committing
# to something on a screen that showed up uninvited.
_ADVISORIES = (
    {
        "id": "dinierto_gba_borders_removed",
        "if": _any_database_configured_or_installed(["Dinierto/MiSTer-GBA-Borders"]),
        "screen": _dinierto_gba_borders_removed_advisory,
    },
)


# The variable the screens of a turn tell the section of the advisories how it ended through.
_ADVISORY_TURN_VARIABLE = "advisory_turn"


def _advisory_turn_ends(how): return [_set(_ADVISORY_TURN_VARIABLE, how), *_navigate_back_effects()]


_NOTIFICATIONS_LAST_LINE = "Notifications like this can be turned Off in the Notifications menu of System Options."


def _with_notifications_last_line(effects): return [
    {**effect, "text": [*effect["text"], " ", _NOTIFICATIONS_LAST_LINE]} if "ui" in effect and "text" in effect else effect
    for effect in effects
]


def _advisory_turn(advisory): return [
    _set(_ADVISORY_TURN_VARIABLE, "open"),
    *_with_notifications_last_line(advisory["screen"](
        done=_advisory_turn_ends("done"),
        again=_navigate_back_effects(),
        later=_advisory_turn_ends("later"),
    )),
]


def _advisories_section(advisories): return {"ui": "advisories"} if len(advisories) == 0 else {
    "ui": "advisories",
    "variables": {
        _ADVISORY_TURN_VARIABLE: {"default": "open", "values": ["open", "done", "later"]},
    },
    "turn_variable": _ADVISORY_TURN_VARIABLE,
    "entries": [
        {"id": advisory["id"], "if": advisory["if"], "effects": _advisory_turn(advisory)}
        for advisory in advisories
    ],
}


# News tell the user, before the main menu, what is new in Update All. Each one shows once, the first
# time the Settings Screen is opened after it came out, the oldest one first.
#
# "id" is the day the news comes out, as YYYYMMDD, followed by its number among the ones of that day,
# from 01 to 99, all as one int: 2026121001 is the first one of the 10th of December of 2026. A news
# always takes an id above every one that came before, since NewsService remembers nothing in
# update_all.json but the id of the last one the user saw. A new install starts at its own day, in
# UTC, followed by 00, so the day of a news is the one in UTC of the release that brings it, and
# never an earlier one, or the installs made in between would take it as seen. A news that got old
# is retired by deleting it.
#
# "screen" builds what shows the news, a chain of effects that has to open a screen. It gets `done`,
# the chain for the screens it opens to end with. A news is seen once its screens come back, a menu
# it sent the user to included:
#
#     {"id": 2026121001, "screen": lambda done: [{"ui": "message", "header": "...", "text": ["..."], "effects": done}]},
_NEWS = (
)


def _news_section(news): return {"ui": "news"} if len(news) == 0 else {
    "ui": "news",
    "entries": [
        {"id": entry["id"], "effects": _with_notifications_last_line(entry["screen"](done=_navigate_back_effects()))}
        for entry in news
    ],
}


def settings_screen_model():
    model = {
    "formatters": {
        "yesno": {"false": "No", "true": "Yes"},
        "yesno_reverse": {"false": "Yes", "true": "No"},
        "enabled": {"false": "Off.", "true": "On."},
        "onoff": {"false": "Off", "true": "On"},
        "enabled_disabled": {"false": "Disabled", "true": "Enabled"},
        "encc_forks": {"pinned_linux": "MiSTer-devel", "devel": "MiSTer-devel (Edge Linux)", "db9": "MiSTer-DB9", "aitorgomez": "AitorGomez Fork"},
        "encc_forks_description": {"pinned_linux": "Official Cores from MiSTer-devel", "devel": "Official Cores with the newest Linux", "db9": "DB9 / SNAC8 forks with ENCC", "aitorgomez": "AitorGomez Fork"},
        "download_beta_cores": {"false": "jtcores", "true": "jtpremium"},
        "download_beta_cores_text": {},
        "coin_op_collection_releases": {"public": "public", "beta": "beta", "alpha": "alpha"},
        "coin_op_collection_releases_text": {},
        "mirror": {"": "Off", "off": "Off", "andi_br": "Andi Brazil"},
        "overscan": {"none": "None", "low": "Low", "medium": "Medium", "high": "High", "maximum": "Max"},
        "bytes_to_gb": {},
        "device_label_message": {},
        "bool_flag_presence_text": {
            "0": "Ignore them entirely",
            "1": "Place them only on its {0} folder",
            "2": "Place them everywhere",
        }
    },
    "variables": {
        # Global variables
        "update_all_version": {"default": "2.11"},
        "device_label": {"default": ""},
        **{frontend["variable"]: {"default": "false", "values": ["false", "true"]} for frontend in _FRONTENDS},
        "stock_mister_ui_active": {"default": "true", "values": ["false", "true"]},
        "main_updater": {"group": ["ua_ini", "db"], "default": "true", "values": ["false", "true"]},
        "encc_forks": {"group": "ua_ini", "default": "pinned_linux", "values": ["pinned_linux", "devel", "db9", "aitorgomez"]},
        "jotego_updater": {"group": ["ua_ini", "db"], "default": "true", "values": ["false", "true"]},
        "download_beta_cores": {"group": "jt_ini", "default": "false", "values": ["false", "true"]},
        "jtcores_private_releases_auto": {"group": "jt_ini", "default": "true", "values": ["true", "false"]},
        "retroaccount_jtbeta_benefit_active": {"default": "false", "values": ["false", "true"]},
        "bios_getter": {"group": ["ua_ini", "separate_db"], "default": "false", "values": ["false", "true"]},
        "arcade_roms_db_downloader": {"group": ["ua_ini", "separate_db"], "default": "false", "values": ["false", "true"]},
        "names_txt_updater": {"group": ["ua_ini", "db"], "default": "false", "values": ["false", "true"]},
        "arcade_organizer": {"group": ["ua_ini", "ao_ini"], "default": "false", "values": ["false", "true"]},

        # Internal variables
        "file_exists": {"default": "false", "values": ["false", "true"]},
        "needs_save": {"default": "false", "values": ["false", "true"]},
        "needs_save_file_list": {"default": ""},
        "mister_video_direct_video_warning": {"default": "false", "values": ["false", "true"]},
        "media_fat_available_space": {"default": "-1"},
        "artwork_space_fits": {"default": ""},
        "manuals_space_fits": {"default": ""},
        "has_arcade_organizer_folders": {"default": "false", "values": ["false", "true"]},
        "has_right_available_code": {"default": "false", "values": ["false", "true"]},
        "retroachievements_cfg_status": {"default": "ok", "values": ["ok", "installed", "missing_credentials", "install_failed"]},
    },
    "base_types": {
        "dialog_sub_menu": {
            "type": "ui",
            "ui": "menu",
            "hotkeys": [{"keys": [27], "action": [{"type": "navigate", "target": "back"}]}],
            "actions": [
                {"title": "Select", "type": "symbol", "symbol": "ok"},
                {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]}
            ],
            "entries": [
                {
                    "id": "back",
                    "title": "BACK",
                    "description": "",
                    "actions": {"ok": [{"type": "navigate", "target": "back"}]}
                },
            ]
        },
        "dialog_sub_menu_toggle": {
            "type": "dialog_sub_menu",
            "actions": [
                'replace',
                {"title": "Select", "type": "symbol", "symbol": "ok"},
                {"title": "Toggle",  "type": "symbol", "symbol": "toggle"},
                {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
            ]
        },
        "dialog_sub_menu_info": {
            "type": "dialog_sub_menu",
            "actions": [
                'replace',
                {"title": "Select", "type": "symbol", "symbol": "ok"},
                {"title": "Info", "type": "symbol", "symbol": "info"},
                {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
            ]
        },
        "dialog_sub_menu_toggle_info": {
            "type": "dialog_sub_menu",
            "actions": [
                'replace',
                {"title": "Select", "type": "symbol", "symbol": "ok"},
                {"title": "Toggle", "type": "symbol", "symbol": "toggle"},
                {"title": "Info", "type": "symbol", "symbol": "info"},
                {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
            ]
        },
    },
    "items": {
        "test_menu": {
            "type": "dialog_sub_menu",
            "header": "Test Menu",
            "text": [
                "This is @Test Text@ aka @'DEBUG'@ to see how ~themes~ look",
                " ",
                "Other key contributors:",
                " ·@TEST@ ~test.com/test~ - Test cores",
                " ·@my bigger test@ ~patreon.com/test~ - Test software",
                " ·@theypsilon@ ~my_url.com/theypsilon~ - The test menu itself!",
                " ",
                "Test out!"
            ],
            "entries": [
                {
                    "title": "# BLACK",
                    "description": "yesno ~formatter~: {main_updater:yesno}",
                    "actions": {"ok": [
                        {
                            "ui": "menu",
                            "header": "Testing black screen!",
                            "text": [
                                "No need to change any of this. This is not meant to be updated",
                                " ",
                                " ·@theypsilon@ ~my_url.com/theypsilon~ - That's black sub theme",
                            ],
                            "alert_level": "black",
                            "preselected_action": "Yes",
                            "entries": [
                                {"title": "# FIRST", "description": "First", "actions": {"ok": []}},
                                {"title": "# SECOND", "description": "Second", "actions": {"ok": []}},
                            ],
                            "actions": [
                                {"title": "Yes", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
                                {"title": "No", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
                            ],
                        },
                    ]}
                },
                {
                    "title": "# RED",
                    "description": "enabled @formatter@: {main_updater:enabled}",
                    "actions": {"ok": [
                        {
                            "ui": "menu",
                            "header": "Testing red screen!",
                            "text": [
                                "No need to change any of this. This is not meant to be updated",
                                " ",
                                " ·@theypsilon@ ~my_url.com/theypsilon~ - That's red sub theme",
                            ],
                            "alert_level": "red",
                            "preselected_action": "Yes",
                            "entries": [
                                {"title": "# FIRST", "description": "First", "actions": {"ok": []}},
                                {"title": "# SECOND", "description": "Second", "actions": {"ok": []}},
                            ],
                            "actions": [
                                {"title": "Yes", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
                                {"title": "No", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
                            ],
                        },
                    ]}
                },
                {
                    "title": "Go to MAIN MENU!",
                    "description": "yesno_reverse formatter: {main_updater:yesno_reverse}",
                    "actions": {"ok": [{"type": "navigate", "target": "main_menu_login"}]}
                },
            ]
        },
        "advisories": _advisories_section(_ADVISORIES),
        "news": _news_section(_NEWS),
        "main_menu_login": _main_menu(retroaccount_logged_in=False),
        "main_menu_account": _main_menu(retroaccount_logged_in=True),
        "retroaccount_account_menu": {
            "type": "dialog_sub_menu",
            "header": "RetroAccount",
            "variables": {
                "retroaccount_domain": {"default": "https://retroaccount.com"},
                "retroaccount_update_all_extras": {"default": "Checking..."},
                "retroaccount_update_all_extras_support": {"default": ""},
                "retroaccount_jtbeta_access": {"default": "Checking..."},
                "retroaccount_jtbeta_access_support": {"default": ""},
                "retroaccount_coin_op_access": {"default": "Checking..."},
                "retroaccount_coin_op_access_support": {"default": ""},
                "retroaccount_device_verified": {"default": "false", "values": ["false", "true"]},
                "retroaccount_device_verification_description": {"default": "FPGA ID not linked"},
                "retroaccount_device_verification_message": {"default": "Linking FPGA ID..."},
                "retroaccount_verified_chip_id_message": {"default": ""},
            },
            "entries": [
                {
                    "title": "# Update All Extras",
                    "description": "{retroaccount_update_all_extras}",
                    "actions": {"ok": [{
                        "ui": "message", "header": "Update All Extras", "text": [
                            "Access the Extended Timeline, Patrons Menu, custom UI themes, and more!",
                            "",
                            "{retroaccount_update_all_extras_support}",
                        ],
                    }]}
                },
                {
                    "title": "# JOTEGO Patreon Access",
                    "description": "{retroaccount_jtbeta_access}",
                    "actions": {"ok": [{
                        "ui": "message", "header": "JOTEGO Patreon Access", "text": [
                            "Get access to JOTEGO beta and release candidate core versions weeks or even months before public release!",
                            "With this benefit, jtbeta.zip is installed automatically, so you don't have to reinstall it by hand with every new release.",
                            "Other Patreon attachments, such as the KAI MRAs, are also installed automatically."
                            "\n",
                            "{retroaccount_jtbeta_access_support}",
                        ],
                    }]}
                },
                {
                    "title": "# Coin-Op Integration",
                    "description": "{retroaccount_coin_op_access}",
                    "actions": {"ok": [{
                        "ui": "message", "header": "Coin-Op Collection Integration", "text": [
                            "Get access to Coin-Op Collection beta and alpha cores before public release!",
                            "With this benefit, your license key coinopkey.zip is installed automatically, so you don't have to download it and copy it by hand every time it gets renewed.",
                            "The Beta and Alpha releases are also installed automatically according to your tier, when the Coin-Op Collection Releases setting is on Auto.",
                            "\n",
                            "{retroaccount_coin_op_access_support}",
                        ],
                    }]}
                },
                {
                    "title": "# Link FPGA ID",
                    "description": "{retroaccount_device_verification_description}",
                    "actions": {"ok": [{
                        "type": "condition",
                        "variable": "retroaccount_device_verified",
                        "true": [{
                            "ui": "message",
                            "header": "FPGA ID Linked",
                            "text": [
                                "This device's FPGA ID is linked to RetroAccount.",
                                "{retroaccount_verified_chip_id_message}",
                            ],
                        }],
                        "false": [{
                            "ui": "confirm",
                            "header": "Link FPGA ID",
                            "text": [
                                "Optional. Some benefits require linking this device's FPGA ID.",
                                "",
                                "What happens next:",
                                "Update All loads a small linker core to read the FPGA ID.",
                                "Then Update All links the ID with RetroAccount.",
                                "The process usually takes around 10 seconds.",
                            ],
                            "preselected_action": "Back",
                            "actions": [
                                {"title": "Continue", "type": "fixed", "fixed": [
                                    {"type": "extract_chip_id"},
                                    {"type": "navigate", "target": "retroaccount_device_verification_status"},
                                ]},
                                {"title": "Back", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
                            ],
                        }],
                    }]}
                },
                {
                    "title": "# Manage Your Account",
                    "description": "More options at {retroaccount_domain}",
                    "actions": {"ok": [{
                        "ui": "message",
                        "header": "Manage Your Account",
                        "text": [
                            "{device_label:device_label_message}",
                            "",
                            "Visit ~{retroaccount_domain}~ to manage your account and explore available features.",
                        ],
                    }]}
                },
                {
                    "title": "# Logout Device",
                    "description": "Log out from this device",
                    "actions": {"ok": [{
                        "ui": "confirm",
                        "header": "Logout Device",
                        "alert_level": "red",
                        "text": [
                            "If you log out, you'll lose access to your benefits.",
                            "",
                            "Are you sure you want to log out from this device?"
                        ],
                        "preselected_action": "No",
                        "actions": [
                            {"title": "Yes", "type": "fixed", "fixed": [
                                {"type": "retroaccount_device_logout"},
                                {"type": "apply_theme"},
                                {"type": "navigate", "target": "main_menu_login"},
                            ]},
                            {"title": "No", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]}
                        ],
                    }]}
                }
            ],
            "on_idle": [{"type": "retroaccount_check_state"}]
        },
        "retroaccount_device_verification_result": {
            "ui": "message",
            "header": "Link FPGA ID",
            "variables": {
                "retroaccount_device_verified": {"default": "false", "values": ["false", "true"]},
                "retroaccount_device_verification_description": {"default": "FPGA ID not linked"},
                "retroaccount_device_verification_message": {"default": "Linking FPGA ID..."},
                "retroaccount_verified_chip_id_message": {"default": ""},
            },
            "text": [
                "{retroaccount_device_verification_message}",
                "{retroaccount_verified_chip_id_message}",
            ],
            "on_idle": [{"type": "retroaccount_attach_chip_id_to_device"}],
        },
        "retroaccount_device_verification_status": {
            "ui": "message",
            "header": "Link FPGA ID",
            "variables": {
                "retroaccount_device_verified": {"default": "false", "values": ["false", "true"]},
                "retroaccount_device_verification_description": {"default": "FPGA ID not linked"},
                "retroaccount_device_verification_message": {"default": "Linking FPGA ID..."},
                "retroaccount_verified_chip_id_message": {"default": ""},
            },
            "text": [
                "{retroaccount_device_verification_message}",
                "{retroaccount_verified_chip_id_message}",
            ],
        },
        "main_distribution_menu": {
            "type": "dialog_sub_menu",
            "header": "Main Distribution Settings",
            "entries": [
                {
                    "title": "# Distribution Enabled",
                    "description": "{main_updater:yesno}",
                    "actions": {
                        "ok": [{"type": "rotate_variable", "target": "main_updater"}],
                    }
                },
                {
                    "title": "# Cores versions",
                    "description": "{encc_forks:encc_forks_description}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "encc_forks"}]}
                },
            ]
        },
        "jtcores_menu": {
            "type": "dialog_sub_menu_info",
            "header": "JTCORES Settings",
            "entries": [
                {
                    "title": "# JTCORES Enabled",
                    "description": "{jotego_updater:yesno}",
                    "actions": {
                        "uninstall": uninstall_db_action("jotego_updater", "jtcores", "JTCORES for MiSTer"),
                        "ok": [{"type": "rotate_variable", "target": "jotego_updater"}],
                    }
                },
                {
                    "title": "# Install Private Releases",
                    "description": "{jtcores_private_releases_auto:download_beta_cores_text}",
                    "actions": {
                        "ok": _rotate_jt_private_releases(),
                        "info": _jtcores_info(),
                    }
                },
            ]
        },
        "coin_op_collection_menu": {
            "type": "dialog_sub_menu_info",
            "header": "Coin-Op Collection Settings",
            "variables": {
                "coin_op_collection_releases": {"group": "coin_op_collection", "default": "public", "values": ["public", "beta", "alpha"]},
                "coin_op_collection_releases_auto": {"group": "coin_op_collection", "default": "true", "values": ["true", "false"]},
                "retroaccount_coin_op_benefit_releases": {"default": "public", "values": ["public", "beta", "alpha"]},
            },
            "entries": [
                {
                    "title": "# Coin-Op",
                    "description": "{coin_op_collection_downloader:enabled_disabled}",
                    "actions": {
                        "uninstall": uninstall_db_action("coin_op_collection_downloader", "Coin-OpCollection/Distribution-MiSTerFPGA", "Coin-Op Collection"),
                        "ok": [{"type": "rotate_variable", "target": "coin_op_collection_downloader"}],
                    }
                },
                {
                    "title": "# Releases",
                    "description": "{coin_op_collection_releases_auto:coin_op_collection_releases_text}",
                    "actions": {
                        "ok": _rotate_coin_op_collection_releases(),
                        "info": _coin_op_collection_info(),
                    }
                },
            ]
        },
        "arcade_roms_database_menu": {
            "type": "dialog_sub_menu",
            "header": "Arcade ROMs Database Settings",
            "variables": {
                "hbmame_filter": {"group": "arcade_roms", "default": "false", "values": ["false", "true"]}
            },
            "entries": [
                {
                    "title": "# Arcade ROMs Database Enabled",
                    "description": "{arcade_roms_db_downloader:yesno}",
                    "actions": {
                        "uninstall": uninstall_db_action(
                            "arcade_roms_db_downloader", "arcade_roms_db", "Arcade ROMs Database"),
                        "ok": [_roms_copyright_notice('arcade_roms_db_downloader')],
                    }
                },
                {
                    "title": "# Include HBMAME ROMs",
                    "description": "{hbmame_filter:yesno_reverse}",
                    "actions": {"ok": [
                        {
                            "type": "condition",
                            "variable": "hbmame_filter",
                            "true": [{"type": "rotate_variable", "target": "hbmame_filter"}],
                            "false": [
                                {
                                    "ui": "confirm",
                                    "header": "Filtering out HBMAME ROMs!",
                                    "text": [
                                        "Do you really want to exclude HBMAME ROMs from the installation process?",
                                        " ",
                                        "This means that some alternative MRAs will not work correctly."
                                    ],
                                    "alert_level": "black",
                                    "preselected_action": "No",
                                    "actions": [
                                        {"title": "Yes", "type": "fixed", "fixed": [{"type": "rotate_variable", "target": "hbmame_filter"}, {"type": "navigate", "target": "back"}]},
                                        {"title": "No", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]}
                                    ],
                                },
                            ]
                        }
                    ]}
                },
            ]
        },
        "names_txt_menu": {
            "type": "dialog_sub_menu",
            "header": "Names TXT Settings",
            "variables": {
                "names_region": {"group": "names_ini", "default": "US", "values": ["US", "EU", "JP"]},
                "names_char_code": {"group": "names_ini", "default": "CHAR18", "values": ["CHAR18", "CHAR28"]},
                "names_sort_code": {"group": "names_ini", "default": "Common", "values": ["Common", "Manufacturer"]},
                "arcade_names_txt": {"group": "db", "default": "true", "values": ["true", "false"]},

                "names_txt_file_warning": {"default": "false", "values": ["false", "true"]},
                "names_char_code_warning": {"default": "false", "values": ["false", "true"]},
            },
            "text": [
                "Installs names.txt file containing curated names for your cores.",
                "You can also contribute to the naming of the cores at:",
                "~https://github.com/ThreepwoodLeBrush/Names_MiSTer~"
            ],
            "entries": [
                {
                    "title": "# Names TXT",
                    "description": "{names_txt_updater:yesno}",
                    "actions": {
                        "ok": _try_toggle_update_names_txt(),
                    }
                },
                {
                    "title": "# Arcade Names TXT",
                    "description": "{arcade_names_txt:yesno}",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id("arcade_names_txt", "Arcade Names TXT"),
                        "ok": [{"type": "rotate_variable", "target": "arcade_names_txt"}],
                    }
                },
                {
                    "title": "# Region",
                    "description": "{names_region}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "names_region"}]}
                },
                {
                    "title": "# Char Code",
                    "description": "{names_char_code}",
                    "actions": {"ok": [
                        {"type": "rotate_variable", "target": "names_char_code"},
                        {"type": "calculate_names_char_code_warning"},
                        {
                            "type": "condition",
                            "variable": "names_char_code_warning",
                            "true": [{
                                "ui": "message",
                                "text": ["It's recommended to set rbf_hide_datecode=1 on MiSTer.ini when using CHAR28"],
                            }],
                            "false": []
                        }
                    ]}
                },
                {
                    "title": "# Sort Code",
                    "description": "{names_sort_code}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "names_sort_code"}]}
                },
                {
                    "title": "# Remove \"names.txt\"",
                    "description": "Back to standard core names based on RBF files",
                    "actions": {"ok": [
                        {"type": "calculate_file_exists", "target": "names.txt"},
                        {
                            "type": "condition",
                            "variable": "file_exists",
                            "true": [{
                                "ui": "confirm",
                                "header": "Are you sure?",
                                "text": ["If you have done changes to names.txt, they will be lost"],
                                "preselected_action": "No",
                                "actions": [
                                    {"title": "Yes", "type": "fixed", "fixed": [
                                        {"type": "remove_file", "target": "names.txt"},
                                        {"ui": "message", "text": ["names.txt Removed"]}
                                    ]},
                                    {"title": "No", "type": "fixed", "fixed": [
                                        {"ui": "message", "text": ["Operation Canceled"]}
                                    ]}
                                ],
                            }],
                            "false": [{"ui": "message", "text": ["names.txt doesn't exist"]}]
                        }
                    ]}
                },
            ]
        },
        "other_cores_menu": {
            "type": "dialog_sub_menu_info",
            "header": "Other Cores",
            "variables": {
                "coin_op_collection_downloader": {"group": ["ua_ini", "db"], "default": "true", "values": ["false", "true"]},
                "theypsilon/RetroAchievementsDB_MiSTer": {"group": "db", "default": "false", "values": ["false", "true"]},
                "arcade_offset_downloader": {"group": ["ua_ini", "db"], "default": "false", "values": ["false", "true"]},
                "llapi_updater": {"group": ["ua_ini", "db"], "default": "false", "values": ["false", "true"]},
                "unofficial_updater": {"group": ["ua_ini", "db"], "default": "false", "values": ["false", "true"]},
                "MikeS11/YC_Builds-MiSTer": {"group": "db", "default": "false", "values": ["false", "true"]},
                "ajgowans/alt-cores": {"group": "db", "default": "false", "values": ["false", "true"]},
                "TheJesusFish/Dual-Ram-Console-Cores": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/megavgmdrive": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/mms2-gb": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/paprium": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/physical-disc": {"group": "db", "default": "false", "values": ["false", "true"]},
            },
            "entries": [
                {
                    "title": "# Coin-Op Collection",
                    "description": "{coin_op_collection_downloader:enabled} Arcades by CoC ({coin_op_collection_releases})",
                    "actions": {
                        "ok": [{"type": "navigate", "target": "coin_op_collection_menu"}],
                        "toggle": [{"type": "rotate_variable", "target": "coin_op_collection_downloader"}],
                    }
                },
                {
                    "title": "# RetroAchievements Cores",
                    "description": "{theypsilon/RetroAchievementsDB_MiSTer:enabled} Cores with achievement support",
                    "actions": {"uninstall": uninstall_db_action_for_id("theypsilon/RetroAchievementsDB_MiSTer", "RetroAchievements Cores", on_success=lambda then: [
                        {"type": "mister_ini_del", "immediate": True, "variable": "theypsilon/RetroAchievementsDB_MiSTer",
                         "target": {"RA_*": {"main": "MiSTer_RA"}}},
                        *then,
                    ]),
                        "ok": _try_toggle_retroachievements_db(),
                        "toggle": _try_toggle_retroachievements_db(),
                        "info": [{
                            "ui": "message",
                            "header": "RetroAchievements Cores",
                            "text": [
                                "RetroAchievements-enabled MiSTer runtime and cores",
                                " ",
                                "Maintainer: odelot",
                            ],
                        }]
                    }
                },
                {
                    "title": "# Physical CD Support",
                    "description": "{MultiDatabases/physical-disc:enabled} Play games from a USB CD drive",
                    "actions": {"uninstall": uninstall_db_action_for_id("MultiDatabases/physical-disc", "Physical CD Support", on_success=lambda then: [
                        {"type": "mister_ini_del", "immediate": True, "variable": "MultiDatabases/physical-disc",
                         "target": {"A0CD-*": {"main": "MiSTer_Physical-CD"}}},
                        *then,
                    ]),
                        "ok": [{
                            "type": "condition",
                            "variable": "MultiDatabases/physical-disc",
                            "true": [{"type": "rotate_variable", "target": "MultiDatabases/physical-disc"}],
                            "false": [
                                {"type": "rotate_variable", "target": "MultiDatabases/physical-disc"},
                                {"type": "mister_ini_add", "variable": "MultiDatabases/physical-disc",
                                 "target": {"A0CD-*": {"main": "MiSTer_Physical-CD"}}},
                            ],
                        }],
                        "info": [{
                            "ui": "message",
                            "header": "Physical CD Support",
                            "text": [
                                "Load games from your USB CD-drive",
                                " ",
                                "Keep other disc readers (Zaparoo)",
                                "disabled during playback.",
                                " ",
                                "Maintainer: Anime0t4ku",
                            ],
                        }],
                    }
                },
                {
                    "title": "# Unofficial Distribution",
                    "description": "{unofficial_updater:enabled} Unofficial, early-access arcade core",
                    "actions": {"uninstall": uninstall_db_action("unofficial_updater", "theypsilon_unofficial_distribution", "Unofficial Distribution"),
                        "ok": [{"type": "rotate_variable", "target": "unofficial_updater"}],
                        "info": [{
                            "ui": "message",
                            "header": "theypsilon Unofficial Distribution",
                            "text": [
                                "An unofficial, early-access arcade core:",
                                "- Nemesis from GX400 Friends",
                                " ",
                                "Maintainer: theypsilon"
                            ],
                        }]
                    }
                },
                {
                    "title": "# Arcade Offset",
                    "description": "{arcade_offset_downloader:enabled} Hacks for popular arcade games",
                    "actions": {"uninstall": uninstall_db_action("arcade_offset_downloader", "arcade_offset_folder", "Arcade Offset"),
                        "ok": [{"type": "rotate_variable", "target": "arcade_offset_downloader"}],
                        "info": [{
                            "ui": "message",
                            "header": "Arcade Offset folder",
                            "text": [
                                "Hacks for popular arcade games",
                                " ",
                                "Maintainer: Toya",
                            ],
                        }]
                    }
                },
                {
                    "title": "# LLAPI Forks Folder",
                    "description": "{llapi_updater:enabled} Core forks with LLAPI support",
                    "actions": {"uninstall": uninstall_db_action("llapi_updater", "llapi_folder", "LLAPI Forks Folder"),
                        "ok": [{"type": "rotate_variable", "target": "llapi_updater"}],
                        "info": [{
                            "ui": "message",
                            "header": "LLAPI Forks Folder",
                            "text": [
                                "Cores for BlisSTer and other addons using the Low-Latency API",
                                " ",
                                "Maintainer: MiSTer-LLAPI",
                            ],
                        }]
                    }
                },
                {
                    "title": "# Y/C Builds",
                    "description": "{MikeS11/YC_Builds-MiSTer:enabled} Core forks with Y/C output",
                    "actions": {"uninstall": uninstall_db_action_for_id("MikeS11/YC_Builds-MiSTer", "Y/C Builds"),
                        "ok": [{
                            "type": "condition",
                            "variable": "MikeS11/YC_Builds-MiSTer",
                            "true": [{"type": "rotate_variable", "target": "MikeS11/YC_Builds-MiSTer"}],
                            "false": [{
                                "ui": "confirm",
                                "header": "You need a compatible cable!",
                                "preselected_action": "No",
                                "text": [
                                    "The Y/C Builds need a modified VGA cable. And if you don't have it, the cores won't display correctly.",
                                    " ",
                                    "Do you have a modified cable compatible with the Y/C Builds?",
                                    " ",
                                    "Maintainer: MikeS11",
                                ],
                                "actions": [
                                    {"title": "Yes", "type": "fixed", "fixed": [{"type": "rotate_variable", "target": "MikeS11/YC_Builds-MiSTer"}, {"type": "navigate", "target": "back"}]},
                                    {"title": "No", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]}
                                ],
                            }]
                        }],
                        "info": [{
                            "ui": "message",
                            "header": "Y/C Builds",
                            "text": [
                                "Builds of console, computer and arcade cores",
                                "with Y/C output.",
                                " ",
                                "Maintainer: MikeS11"
                            ],
                        }]
                    }
                },
                {
                    "title": "# Paprium MegaDrive",
                    "description": "{MultiDatabases/paprium:enabled} Mega Drive core for Paprium",
                    "actions": {"uninstall": uninstall_db_action_for_id("MultiDatabases/paprium", "Paprium MegaDrive"),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/paprium",
                            "Paprium MegaDrive",
                            [
                                "Paprium MegaDrive requires your own copy of the game.",
                                "You can launch Paprium MegaDrive from MiSTer's Custom Cores folder.",
                                "Copy the Paprium ROM to:",
                                "games/PapriumMD/Paprium.md",
                                " ",
                                "Maintainer: thekoalakoa",
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "Paprium MegaDrive",
                            "text": [
                                "Standalone FPGA Mega Drive core built for Paprium.",
                                "It recreates Paprium's cartridge hardware in FPGA, including its sound chip, and runs the cartridge's processor on the included Little-Man Firmware.",
                                "It lets you play Paprium from MiSTer's main menu, with the music made from your own copy of the game, as the cartridge does.",
                                " ",
                                "You can launch Paprium MegaDrive from MiSTer's Custom Cores folder.",
                                "Its launcher loads the Little-Man Firmware and then your ROM if it is named Paprium.md; otherwise, pick your ROM from the OSD.",
                                "You must add your own copy of Paprium manually before playing.",
                                " ",
                                "Maintainer: thekoalakoa",
                            ],
                        }],
                    }
                },
                {
                    "title": "# MMS2 GB Core",
                    "description": "{MultiDatabases/mms2-gb:enabled} Physical Game Boy cartridges",
                    "actions": {"uninstall": uninstall_db_action_for_id("MultiDatabases/mms2-gb", "MMS2 GB Core"),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/mms2-gb",
                            "MMS2 GB Core",
                            [
                                "MMS2 GB Core plays physical Game Boy and Game Boy Color cartridges.",
                                "You can launch the MMS2 GB core from Load GB-GBC Cartridge in MiSTer's main menu.",
                                "It requires a Heber Multisystem 2 with compatible cartridge hardware.",
                                "Hold the USER button while inserting or removing a cartridge.",
                                " ",
                                "Maintainer: Heber-co-uk",
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "MMS2 GB Core",
                            "text": [
                                "Plays physical Game Boy and Game Boy",
                                "Color cartridges.",
                                " ",
                                "Requires a Heber Multisystem 2 with",
                                "compatible cartridge hardware.",
                                "Hold the USER button while inserting",
                                "or removing a cartridge.",
                                " ",
                                "You can launch the MMS2 GB core from Load GB-GBC Cartridge in MiSTer's main menu.",
                                " ",
                                "Maintainer: Heber-co-uk",
                            ],
                        }],
                    }
                },
                {
                    "title": "# Alt Cores",
                    "description": "{ajgowans/alt-cores:enabled} Overclocked and legacy builds",
                    "actions": {"uninstall": uninstall_db_action_for_id("ajgowans/alt-cores", "Alt Cores"),
                        "ok": [{"type": "rotate_variable", "target": "ajgowans/alt-cores"}],
                        "info": [{
                            "ui": "message",
                            "header": "Alt Cores",
                            "text": [
                                "Modified versions of some cores. Folder: Other",
                                " ",
                                "Maintainer: Moondandy"
                            ],
                        }]
                    }
                },
                {
                    "title": "# Dual RAM Console Cores",
                    "description": "{TheJesusFish/Dual-Ram-Console-Cores:enabled} Console cores with dual SDRAM",
                    "actions": {"uninstall": uninstall_db_action_for_id("TheJesusFish/Dual-Ram-Console-Cores", "Dual RAM Console Cores"),
                        "ok": [{
                            "type": "condition",
                            "variable": "TheJesusFish/Dual-Ram-Console-Cores",
                            "true": [{"type": "rotate_variable", "target": "TheJesusFish/Dual-Ram-Console-Cores"}],
                            "false": [{
                                "ui": "confirm",
                                "alert_level": "black",
                                "header": "Dual SDRAM required!",
                                "preselected_action": "No",
                                "text": [
                                    "Only users who have two SDRAMs in their MiSTer should enable this option.",
                                    " ",
                                    "Do you have dual SDRAM modules installed?",
                                    " ",
                                    "Maintainer: TheJesusFish",
                                ],
                                "actions": [
                                    {"title": "Yes", "type": "fixed", "fixed": [{"type": "rotate_variable", "target": "TheJesusFish/Dual-Ram-Console-Cores"}, {"type": "navigate", "target": "back"}]},
                                    {"title": "No", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]}
                                ],
                            }]
                        }],
                        "info": [{
                            "ui": "message",
                            "header": "Dual RAM Console Cores",
                            "text": [
                                "Console cores with dual SDRAM support.",
                                " ",
                                "Maintainer: TheJesusFish",
                            ],
                        }]
                    }
                },
                {
                    "title": "# MegaVGMDrive",
                    "description": "{MultiDatabases/megavgmdrive:enabled} MD VGM music player core",
                    "actions": {"uninstall": uninstall_db_action_for_id("MultiDatabases/megavgmdrive", "MegaVGMDrive"),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/megavgmdrive",
                            "MegaVGMDrive",
                            [
                                "MegaVGMDrive plays VGM music files that you provide.",
                                "You can launch MegaVGMDrive from MiSTer's Custom Cores folder.",
                                "Copy them to:",
                                "games/MegaVGMDrive/",
                                " ",
                                "Maintainer: dai-VGM",
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "MegaVGMDrive",
                            "text": [
                                "Standalone FPGA music-player core.",
                                "It recreates Mega Drive/Genesis and supported Sega arcade sound chips in FPGA hardware to play VGM tracks.",
                                "It behaves like a hardware jukebox where you select VGM tracks and listen to game music generated by those sound cores.",
                                " ",
                                "You can launch MegaVGMDrive from MiSTer's Custom Cores folder.",
                                "You must manually add the VGM music files you want to hear.",
                                " ",
                                "Maintainer: dai-VGM",
                            ],
                        }],
                    }
                },
                {
                    "title": "# Hybrid Cores",
                    "description": "Hybrid FPGA/ARM cores and ports",
                    "actions": {"ok": [{
                        "ui": "message",
                        "header": "About Hybrid Cores",
                        "text": [
                            "Hybrid cores combine FPGA logic with software running on MiSTer's ARM processor.",
                            " ",
                            "Unlike traditional MiSTer cores, they do not recreate the complete system in FPGA hardware.",
                            "The FPGA is therefore not fully taken advantage of when using these cores.",
                        ],
                        "effects": [{"type": "navigate", "target": "hybrid_cores_menu"}],
                    }]}
                },
            ]
        },
        "hybrid_cores_menu": {
            "type": "dialog_sub_menu_info",
            "header": "Hybrid Cores",
            "variables": {
                "MultiDatabases/maldita-castilla": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/sonic-mania": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/dreamster": {"group": "db", "default": "false", "values": ["false", "true"]},
                "nds4mister": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/duke3d": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/mister-quake": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/diablo": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/nblood": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/solarus": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/3s-arm": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MiSTerOrganize/MiSTer_Frontier": {"group": "db", "default": "false", "values": ["false", "true"]},
            },
            "entries": [
                {
                    "title": "# Maldita Castilla MiSTer",
                    "description": "{MultiDatabases/maldita-castilla:enabled} Ready-to-play arcade action game",
                    "actions": {"uninstall": uninstall_db_action_for_id("MultiDatabases/maldita-castilla", "Maldita Castilla MiSTer", on_success=lambda then: [
                        {"type": "mister_ini_del", "immediate": True, "variable": "MultiDatabases/maldita-castilla",
                         "target": {
                             "Maldita Castilla": {"main": None},
                         }},
                        *then,
                    ]),
                        "ok": [{
                            "type": "condition",
                            "variable": "MultiDatabases/maldita-castilla",
                            "true": [{"type": "rotate_variable", "target": "MultiDatabases/maldita-castilla"}],
                            "false": [{
                                "ui": "confirm",
                                "header": "Enable Maldita Castilla MiSTer?",
                                "preselected_action": "Yes",
                                "text": [
                                    "Maldita Castilla MiSTer runs Locomalito's arcade action game on MiSTer's ARM processor, while a custom FPGA core accelerates its graphics.",
                                    "Locomalito publishes the included original game under the CC BY-NC-ND 4.0 license, so it is ready to play right after updating.",
                                    "For more content, you can get the commercial Maldita Castilla EX separately.",
                                    " ",
                                    "You can launch Maldita Castilla MiSTer from MiSTer's Other folder.",
                                    " ",
                                    "Maintainer: gmcnaught",
                                ],
                                "actions": [
                                    {"title": "Yes", "type": "fixed", "fixed": [
                                        {"type": "rotate_variable", "target": "MultiDatabases/maldita-castilla"},
                                        {"type": "mister_ini_add", "variable": "MultiDatabases/maldita-castilla",
                                         "target": {
                                             "Maldita Castilla": {"main": "/media/fat/games/gmloader/platform/MiSTer_hybrid"},
                                         }},
                                        {"type": "navigate", "target": "back"},
                                    ]},
                                    {"title": "No", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
                                ],
                            }],
                        }],
                        "info": [{
                            "ui": "message",
                            "header": "Maldita Castilla MiSTer",
                            "text": [
                                "Maldita Castilla MiSTer runs Locomalito's arcade action game on MiSTer's ARM processor, while a custom FPGA core accelerates its graphics.",
                                " ",
                                "Enabling this database installs the complete game, along with its ARM engine, FPGA core, and launcher scripts.",
                                "Locomalito publishes the included original game under the CC BY-NC-ND 4.0 license, so it is ready to play right after updating.",
                                "For more content, you can get the commercial Maldita Castilla EX separately.",
                                " ",
                                "You can launch Maldita Castilla MiSTer from MiSTer's Other folder.",
                                " ",
                                "Maintainer: gmcnaught",
                            ],
                        }],
                    }
                },
                {
                    "title": "# Sonic Mania MiSTer",
                    "description": "{MultiDatabases/sonic-mania:enabled} Sonic Mania native port",
                    "actions": {"uninstall": uninstall_db_action_for_id("MultiDatabases/sonic-mania", "Sonic Mania MiSTer", on_success=lambda then: [
                        {"type": "mister_ini_del", "immediate": True, "variable": "MultiDatabases/sonic-mania",
                         "target": {
                             "Sonic Mania": {"main": "MiSTer_SonicMania"},
                             "Sonic Mania (4:3)": {"main": "MiSTer_SonicMania"},
                         }},
                        *then,
                    ]),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/sonic-mania",
                            "Sonic Mania MiSTer",
                            [
                                "Sonic Mania runs as a native recompilation of its reverse-engineered engine, in software rather than in the FPGA.",
                                "You can launch Sonic Mania MiSTer from MiSTer's Other folder.",
                                " ",
                                "Sonic Mania MiSTer requires Data.rsdk from your own Sonic Mania installation.",
                                "Copy it to:",
                                "games/sonic-mania/Data.rsdk",
                                " ",
                                "Maintainer: kimchiman52",
                            ],
                            [
                                {"type": "mister_ini_add", "variable": "MultiDatabases/sonic-mania",
                                 "target": {
                                     "Sonic Mania": {"main": "MiSTer_SonicMania"},
                                     "Sonic Mania (4:3)": {"main": "MiSTer_SonicMania"},
                                 }},
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "Sonic Mania MiSTer",
                            "text": [
                                "Sonic Mania runs as a native recompilation of its reverse-engineered engine, in software rather than in the FPGA.",
                                " ",
                                "Enabling this database installs the Sonic Mania RSDKv5 runtime, MiSTer launcher, and 16:9 and 4:3 display cores.",
                                "You can launch and play Sonic Mania from MiSTer's main menu in either 16:9 or 4:3.",
                                " ",
                                "You can launch Sonic Mania MiSTer from MiSTer's Other folder.",
                                "You must manually add game data from your own Sonic Mania installation before playing.",
                                " ",
                                "Maintainer: kimchiman52",
                            ],
                        }],
                    }
                },
                {
                    "title": "# DreamSTer",
                    "description": "{MultiDatabases/dreamster:enabled} Experimental Dreamcast emulator",
                    "actions": {"uninstall": uninstall_db_action_for_id("MultiDatabases/dreamster", "DreamSTer"),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/dreamster",
                            "DreamSTer",
                            [
                                "DreamSTer is an experimental Dreamcast emulator that runs the console's processor in software and renders its graphics in the FPGA.",
                                "You can launch DreamSTer from MiSTer's Scripts folder.",
                                " ",
                                "DreamSTer requires Dreamcast BIOS files.",
                                "Copy dc_boot.bin and dc_flash.bin to:",
                                "games/Dreamcast/",
                                " ",
                                "Maintainer: skmp",
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "DreamSTer",
                            "text": [
                                "DreamSTer is an experimental Dreamcast emulator that runs the console's processor in software and renders its graphics in the FPGA.",
                                " ",
                                "Enabling this database installs the DreamSTer emulator, including its launcher, TUI, minicast runtime and polly2-rtl FPGA renderer.",
                                "Its game browser lets you browse and launch supported Dreamcast games directly on MiSTer, with experimental compatibility.",
                                " ",
                                "You can launch DreamSTer from MiSTer's Scripts folder.",
                                "You must add Dreamcast BIOS and game files manually before playing.",
                                " ",
                                "Maintainer: skmp",
                            ],
                        }],
                    }
                },
                {
                    "title": "# NDS4MiSTer",
                    "description": "{nds4mister:enabled} Experimental Nintendo DS core",
                    "actions": {"uninstall": uninstall_db_action_for_id("nds4mister", "NDS4MiSTer"),
                        "ok": _try_toggle_with_user_dependency(
                            "nds4mister",
                            "NDS4MiSTer",
                            [
                                "NDS4MiSTer is an experimental Nintendo DS core that runs the DS processors and sound in the FPGA, while MiSTer's ARM processor renders the graphics, with FPGA acceleration for part of the 3D.",
                                "You can launch NDS4MiSTer from MiSTer's Scripts folder.",
                                " ",
                                "NDS4MiSTer requires your own Nintendo DS games as uncompressed .nds files.",
                                "Copy them to:",
                                "games/NDS/",
                                "It has only been tested with a 128 MB SDRAM expansion board.",
                                " ",
                                "Maintainer: SplashDev88",
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "NDS4MiSTer",
                            "text": [
                                "NDS4MiSTer is an experimental Nintendo DS core that runs the DS processors and sound in the FPGA, while MiSTer's ARM processor renders the graphics, with FPGA acceleration for part of the 3D.",
                                " ",
                                "Enabling this database installs the NDS4MiSTer runtime, including its launcher, FPGA core, ARM host and renderer, kernel modules, and movie support.",
                                "You can play Nintendo DS games with both screens, using a mouse or a controller's right analog stick for touch input.",
                                "Compatibility, speed and sound vary by game, and full speed is not guaranteed.",
                                " ",
                                "You can launch NDS4MiSTer from MiSTer's Scripts folder.",
                                "You must manually add your own uncompressed Nintendo DS games, and it has only been tested with a 128 MB SDRAM expansion board.",
                                " ",
                                "Maintainer: SplashDev88",
                            ],
                        }],
                    }
                },
                {
                    "title": "# MiSTer Duke3D",
                    "description": "{MultiDatabases/duke3d:enabled} Duke Nukem 3D engine port",
                    "actions": {"uninstall": uninstall_db_action_for_id("MultiDatabases/duke3d", "MiSTer Duke3D", on_success=lambda then: [
                        {"type": "mister_ini_del", "immediate": True, "variable": "MultiDatabases/duke3d",
                         "target": {
                             "DUKE3D": {"main": "Mister_duke3d", "vga_scaler": "0"},
                             "Mister_duke3d": {"main": "Mister_duke3d", "vga_scaler": "0"},
                         }},
                        *then,
                    ]),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/duke3d",
                            "MiSTer Duke3D",
                            [
                                "MiSTer Duke3D is a native engine port that runs in software rather than in the FPGA.",
                                "You can launch MiSTer Duke3D from MiSTer's Other folder.",
                                " ",
                                "MiSTer Duke3D requires DUKE3D.GRP from your own game installation.",
                                "Copy it to:",
                                "games/DUKE3D/duke3d.grp",
                                " ",
                                "Maintainer: neofreno",
                            ],
                            [
                                {"type": "mister_ini_add", "variable": "MultiDatabases/duke3d",
                                 "target": {
                                     "DUKE3D": {"main": "Mister_duke3d", "vga_scaler": "0"},
                                     "Mister_duke3d": {"main": "Mister_duke3d", "vga_scaler": "0"},
                                 }},
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "MiSTer Duke3D",
                            "text": [
                                "MiSTer Duke3D is a native engine port that runs in software rather than in the FPGA.",
                                " ",
                                "Enabling this database installs the Duke Nukem 3D engine runtime, MiSTer launcher, and display core.",
                                "You can launch and play Duke Nukem 3D directly from MiSTer's main menu with its original software-rendered look.",
                                " ",
                                "You can launch MiSTer Duke3D from MiSTer's Other folder.",
                                "You must manually add game data from your own Duke Nukem 3D installation before playing.",
                                " ",
                                "Maintainer: neofreno",
                            ],
                        }],
                    }
                },
                {
                    "title": "# MiSTer Quake",
                    "description": "{MultiDatabases/mister-quake:enabled} Quake engine port",
                    "actions": {"uninstall": uninstall_db_action_for_id("MultiDatabases/mister-quake", "MiSTer Quake", on_success=lambda then: [
                        {"type": "mister_ini_del", "immediate": True, "variable": "MultiDatabases/mister-quake",
                         "target": {
                             "Quake": {"main": "MiSTer_Quake", "vga_scaler": "0"},
                             "MiSTer_Quake": {"main": "MiSTer_Quake", "vga_scaler": "0"},
                         }},
                        *then,
                    ]),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/mister-quake",
                            "MiSTer Quake",
                            [
                                "MiSTer Quake is a native engine port that runs in software rather than in the FPGA.",
                                "You can launch MiSTer Quake from MiSTer's Other folder.",
                                " ",
                                "MiSTer Quake requires PAK0.PAK from your own game installation.",
                                "Copy it to:",
                                "games/quake/id1/",
                                " ",
                                "Maintainer: neofreno",
                            ],
                            [
                                {"type": "mister_ini_add", "variable": "MultiDatabases/mister-quake",
                                 "target": {
                                     "Quake": {"main": "MiSTer_Quake", "vga_scaler": "0"},
                                     "MiSTer_Quake": {"main": "MiSTer_Quake", "vga_scaler": "0"},
                                 }},
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "MiSTer Quake",
                            "text": [
                                "MiSTer Quake is a native engine port that runs in software rather than in the FPGA.",
                                " ",
                                "Enabling this database installs the Quake engine runtime, MiSTer launcher, and display core.",
                                "You can launch and play Quake directly from MiSTer's main menu with its original software-rendered look.",
                                " ",
                                "You can launch MiSTer Quake from MiSTer's Other folder.",
                                "You must manually add game data from your own Quake installation before playing.",
                                " ",
                                "Maintainer: neofreno",
                            ],
                        }],
                    }
                },
                {
                    "title": "# Diablo MiSTer",
                    "description": "{MultiDatabases/diablo:enabled} Diablo and Hellfire engine port",
                    "actions": {"uninstall": uninstall_db_action_for_id("MultiDatabases/diablo", "Diablo MiSTer"),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/diablo",
                            "Diablo MiSTer",
                            [
                                "Diablo MiSTer runs the DevilutionX engine port of Diablo and Hellfire in software rather than in the FPGA.",
                                "You can launch Diablo and Hellfire from MiSTer's Other folder.",
                                " ",
                                "Copy DIABDAT.MPQ from your own Diablo installation to:",
                                "games/Diablo/",
                                "For the Hellfire expansion, also copy hellfire.mpq, hfmonk.mpq, hfmusic.mpq, and hfvoice.mpq from your own Hellfire installation there.",
                                " ",
                                "Maintainer: Meathax",
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "Diablo MiSTer",
                            "text": [
                                "Diablo MiSTer runs the DevilutionX engine port of Diablo and Hellfire in software rather than in the FPGA.",
                                " ",
                                "Enabling this database installs the Diablo and Hellfire cores, the DevilutionX engine with its launcher, and the shareware and language data.",
                                "You can play the full Diablo and Hellfire campaigns with your own game data.",
                                " ",
                                "You can launch Diablo and Hellfire from MiSTer's Other folder.",
                                "You must manually add game data from your own Diablo and Hellfire installations for the full campaigns.",
                                " ",
                                "Maintainer: Meathax",
                            ],
                        }],
                    }
                },
                {
                    "title": "# NBlood MiSTer",
                    "description": "{MultiDatabases/nblood:enabled} Blood engine port",
                    "actions": {"uninstall": uninstall_db_action_for_id("MultiDatabases/nblood", "NBlood MiSTer", on_success=lambda then: [
                        {"type": "mister_ini_del", "immediate": True, "variable": "MultiDatabases/nblood",
                         "target": {
                             "NBlood": {"main": "Mister_NBlood"},
                             "Mister_NBlood": {"main": "Mister_NBlood"},
                         }},
                        *then,
                    ]),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/nblood",
                            "NBlood MiSTer",
                            [
                                "NBlood is a Blood source port that runs in software rather than in the FPGA.",
                                "You can launch NBlood from MiSTer's Other folder.",
                                " ",
                                "NBlood requires data from your own Blood: Fresh Supply installation.",
                                "Copy these files from that installation to:",
                                "games/NBlood/",
                                "BLOOD.INI, BLOOD.RFF, GUI.RFF, SOUNDS.RFF, SURFACE.DAT, VOXEL.DAT, and TILES000.ART through TILES017.ART.",
                                "Optional game data: movie/ for cutscenes; BLOOD000.DEM through BLOOD003.DEM for demos; and the contents of addons/Cryptic Passage/ for that expansion.",
                                " ",
                                "Maintainer: Meathax",
                            ],
                            [
                                {"type": "mister_ini_add", "variable": "MultiDatabases/nblood",
                                 "target": {
                                     "NBlood": {"main": "Mister_NBlood"},
                                     "Mister_NBlood": {"main": "Mister_NBlood"},
                                 }},
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "NBlood MiSTer",
                            "text": [
                                "NBlood is a Blood source port that runs in software rather than in the FPGA.",
                                " ",
                                "Enabling this database installs the Blood engine runtime, MiSTer launcher, and display core.",
                                "You can launch and play Blood directly from MiSTer's main menu with its original software-rendered look.",
                                " ",
                                "You can launch NBlood from MiSTer's Other folder.",
                                "You must manually add game data from your own Blood: Fresh Supply installation before playing.",
                                " ",
                                "Maintainer: Meathax",
                            ],
                        }],
                    }
                },
                {
                    "title": "# Solarus MiSTer",
                    "description": "{MultiDatabases/solarus:enabled} Solarus 2D action-RPG engine",
                    "actions": {"uninstall": uninstall_db_action_for_id("MultiDatabases/solarus", "Solarus MiSTer"),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/solarus",
                            "Solarus MiSTer",
                            [
                                "Solarus MiSTer runs the Solarus 2D action-RPG engine in software rather than in the FPGA.",
                                "You can launch Solarus MiSTer from MiSTer's Scripts folder.",
                                " ",
                                "Solarus MiSTer requires a 128 MB SDRAM expansion board.",
                                "It also requires quests, which are separate downloads.",
                                "Copy their .sol files to:",
                                "games/Solarus/quests/",
                                "After updating, run Scripts/Solarus.sh once to finish setup.",
                                " ",
                                "Maintainer: gmcnaught",
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "Solarus MiSTer",
                            "text": [
                                "Solarus MiSTer runs the Solarus 2D action-RPG engine in software rather than in the FPGA.",
                                " ",
                                "Enabling this database installs the Solarus engine, its display core, launcher scripts and documentation.",
                                "You can play Solarus quests, such as fan-made Zelda-like adventures, from MiSTer's main menu, picking one from the OSD with Load Quest.",
                                " ",
                                "You can launch Solarus MiSTer from MiSTer's Scripts folder.",
                                "You must manually add the quests you want to play, and a 128 MB SDRAM expansion board is required.",
                                " ",
                                "Maintainer: gmcnaught",
                            ],
                        }],
                    }
                },
                {
                    "title": "# 3S-ARM",
                    "description": "{MultiDatabases/3s-arm:enabled} Street Fighter III: 3rd Strike port",
                    "actions": {"uninstall": uninstall_db_action_for_id("MultiDatabases/3s-arm", "3S-ARM", on_success=lambda then: [
                        {"type": "mister_ini_del", "immediate": True, "variable": "MultiDatabases/3s-arm",
                         "target": {
                             "3S-ARM": {"main": "MiSTer_3S-ARM"},
                         }},
                        *then,
                    ]),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/3s-arm",
                            "3S-ARM",
                            [
                                "3S-ARM is a native port of Street Fighter III: 3rd Strike that runs in software rather than in the FPGA.",
                                "You can launch 3S-ARM from MiSTer's Other folder.",
                                " ",
                                "3S-ARM requires the sfiii3.zip CPS-3 arcade romset.",
                                "Copy it to:",
                                "games/mame/",
                                "SF33RD.AFS from your own PlayStation 2 copy of the game is optional and adds the arranged soundtrack.",
                                "Copy it to:",
                                "games/3s-arm/resources/SF33RD.AFS",
                                " ",
                                "Maintainer: kimchiman52",
                            ],
                            [
                                {"type": "mister_ini_add", "variable": "MultiDatabases/3s-arm",
                                 "target": {
                                     "3S-ARM": {"main": "MiSTer_3S-ARM"},
                                 }},
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "3S-ARM",
                            "text": [
                                "3S-ARM is a native port of Street Fighter III: 3rd Strike that runs in software rather than in the FPGA.",
                                " ",
                                "Enabling this database installs the 3rd Strike runtime, MiSTer launcher, and display core.",
                                "You can launch and play Street Fighter III: 3rd Strike directly from MiSTer's main menu.",
                                " ",
                                "You can launch 3S-ARM from MiSTer's Other folder.",
                                "You must manually add the sfiii3.zip arcade romset before playing.",
                                " ",
                                "Maintainer: kimchiman52",
                            ],
                        }],
                    }
                },
                {
                    "title": "# MiSTer Frontier",
                    "description": "{MiSTerOrganize/MiSTer_Frontier:enabled} PICO-8 and OpenBOR engine ports",
                    "actions": {"uninstall": uninstall_db_action_for_id("MiSTerOrganize/MiSTer_Frontier", "MiSTer Frontier"),
                        "ok": _try_toggle_with_user_dependency(
                            "MiSTerOrganize/MiSTer_Frontier",
                            "MiSTer Frontier",
                            [
                                "MiSTer Frontier's PICO-8 emulator and OpenBOR engine ports run in software rather than in the FPGA.",
                                "You can launch MiSTer Frontier's cores from MiSTer's Other folder.",
                                " ",
                                "MiSTer Frontier requires you to provide the games you want to run.",
                                "Copy PICO-8 carts (.p8 or .p8.png) to:",
                                "games/PICO-8/Carts/",
                                "Copy OpenBOR game modules (.pak) to:",
                                "games/OpenBOR/Paks/",
                                "After updating, run Scripts/Install_MiSTer_Frontier.sh once to finish setup.",
                                " ",
                                "Maintainer: MiSTerOrganize",
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "MiSTer Frontier",
                            "text": [
                                "MiSTer Frontier's PICO-8 emulator and OpenBOR engine ports run in software rather than in the FPGA.",
                                " ",
                                "Enabling this database installs the PICO-8 emulator and legacy and modern OpenBOR engine ports, with their MiSTer launchers, FPGA output cores, and documentation.",
                                "You can launch PICO-8 carts and legacy or modern OpenBOR games from MiSTer's main menu with native video and audio output.",
                                " ",
                                "You can launch MiSTer Frontier's cores from MiSTer's Other folder.",
                                "You must manually add the PICO-8 carts and OpenBOR game modules you want to play.",
                                " ",
                                "Maintainer: MiSTerOrganize",
                            ],
                        }]
                    }
                },
            ]
        },
        "tools_and_scripts_menu": {
            "type": "dialog_sub_menu_info",
            "header": "Tools & Scripts",
            "variables": {
                "mistersam_files_downloader": {"group": ["ua_ini", "db"], "default": "false", "values": ["false", "true"]},
                "ajgowans/240p": {"group": "db", "default": "false", "values": ["false", "true"]},
                "mrext/all": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/mister-dvd": {"group": "db", "default": "false", "values": ["false", "true"]},
                "anime0t4ku_mister_scripts": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/cifs-scripts": {"group": "db", "default": "false", "values": ["false", "true"]},
                "chipster6502/MiSTer_monitor_DB": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/mister-hifi": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/misterfin": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/disc-tools": {"group": "db", "default": "false", "values": ["false", "true"]},
                "MultiDatabases/shmup-deck": {"group": "db", "default": "false", "values": ["false", "true"]},
                "tty2oled_files_downloader": {"group": ["ua_ini", "db"], "default": "false", "values": ["false", "true"]},
                "i2c2oled_files_downloader": {"group": ["ua_ini", "db"], "default": "false", "values": ["false", "true"]},
                "retrospy/retrospy-MiSTer": {"group": "db", "default": "false", "values": ["false", "true"]},
                "ZaparooProject/Zaparoo_MiSTer": {"group": "db", "default": "false", "values": ["false", "true"]},
            },
            "entries": [
                {
                    "id": "zaparoo",
                    "title": "# Zaparoo",
                    "description": "{ZaparooProject/Zaparoo_MiSTer:enabled} NFC Launcher (Zaparoo Core)",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id(
                            "ZaparooProject/Zaparoo_MiSTer",
                            "Zaparoo",
                            on_success=lambda then: _uninstall_frontend_cleanup_effects(_ZAPAROO_FRONTEND, then),
                        ),
                        "ok": _try_toggle_zaparoo_database(),
                        "info": [{
                            "ui": "message",
                            "header": "Zaparoo",
                            "text": [
                                "Installs Zaparoo Core, the NFC card launcher, as Scripts/zaparoo.sh,",
                                "plus the Zaparoo Frontend files under zaparoo/.",
                                " ",
                                "Run Scripts > zaparoo once to enable Core as a startup service.",
                                "Turn the frontend On from the Frontends menu.",
                                " ",
                                "Maintainer: wizzo",
                            ],
                        }],
                    }
                },
                {
                    "id": "arcade_organizer",
                    "title": "# Arcade Organizer",
                    "description": "{arcade_organizer:enabled} Creates folder for easy navigation",
                    "actions": {
                        "ok": [{"type": "navigate", "target": "arcade_organizer_menu"}],
                        "toggle": [{"type": "rotate_variable", "target": "arcade_organizer"}],
                    }
                },
                {
                    "title": "# Names TXT",
                    "description": "{names_txt_updater:enabled} Better core names in the menus",
                    "actions": {
                        "ok": [{"type": "navigate", "target": "names_txt_menu"}],
                        "toggle": _try_toggle_update_names_txt(),
                    }
                },
                {
                    "title": "# MiSTer Extensions (wizzo)",
                    "description": "{mrext/all:enabled} Search, Random, Remote and more",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id("mrext/all", "MiSTer Extensions"),
                        "ok": _try_toggle_mrext_with_zaparoo_prompt(),
                    }
                },
                {
                    "title": "# MiSTer Super Attract Mode",
                    "description": "{mistersam_files_downloader:enabled} Plays random games while idle",
                    "actions": {
                        "uninstall": uninstall_db_action(
                            "mistersam_files_downloader", "MiSTer_SAM_files", "MiSTer Super Attract Mode"),
                        "ok": [{"type": "rotate_variable", "target": "mistersam_files_downloader"}],
                    }
                },
                {
                    "title": "# 240p Test Suites",
                    "description": "{ajgowans/240p:enabled} Test ROMs and core for calibration",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id("ajgowans/240p", "240p Test Suites"),
                        "ok": [{"type": "rotate_variable", "target": "ajgowans/240p"}],
                        "info": [{
                            "ui": "message",
                            "header": "240p Test Suites",
                            "text": [
                                "Includes a 240p core in Utilities.",
                                "The 240p ROMs are available for these systems:",
                                "Gameboy, GBA, Master System, MegaCD, Megadrive, MiSTer, N64, Neo Geo,",
                                "Neo Geo CD, NES, Playstation, Sega 32X, Saturn, SNES, TurboGrafx16,",
                                "TurboGrafx16 CD",
                                " ",
                                "Maintainer: Moondandy",
                            ],
                        }],
                    }
                },
                {
                    "id": "analogue_pocket",
                    "title": "# Analogue Pocket",
                    "description": "Firmware Update & Backups",
                    "actions": {"ok": [{"type": "navigate", "target": "analogue_pocket_menu"}]}
                },
                {
                    "title": "# Anime0t4ku MiSTer Scripts",
                    "description": "{anime0t4ku_mister_scripts:enabled} Time, saves, wallpaper and more",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id(
                            "anime0t4ku_mister_scripts", "Anime0t4ku MiSTer Scripts"),
                        "ok": [{"type": "rotate_variable", "target": "anime0t4ku_mister_scripts"}],
                    }
                },
                {
                    "title": "# CIFS Scripts",
                    "description": "{MultiDatabases/cifs-scripts:enabled} Mount a NAS or PC network share",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id("MultiDatabases/cifs-scripts", "CIFS Scripts"),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/cifs-scripts",
                            "CIFS Scripts",
                            [
                                "CIFS Scripts are the official scripts that mount a network share on your MiSTer.",
                                "You can run cifs_mount and cifs_umount from MiSTer's Scripts folder.",
                                " ",
                                "CIFS Scripts require your own CIFS/SMB share on a NAS or PC in your network.",
                                "Write your share settings, one per line, and save them as:",
                                "Scripts/cifs_mount.ini",
                                'The settings look like SERVER="192.168.1.10", SHARE="MiSTer", USERNAME="mister" and PASSWORD="secret". Only SERVER is mandatory.',
                                " ",
                                "WARNING: cifs_mount.sh and cifs_umount.sh are overwrite protected.",
                                "This means a script already installed on your MiSTer is never replaced, so it stops receiving new versions.",
                                "To get a new version, delete the script and run Update All again. Settings edited inside the script get lost.",
                                "Updates never touch Scripts/cifs_mount.ini, so settings saved there are kept.",
                                " ",
                                "Maintainer: MiSTer-devel",
                            ],
                            alert_level="red",
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "CIFS Scripts",
                            "text": [
                                "CIFS Scripts are the official scripts that mount a network share on your MiSTer.",
                                " ",
                                "Enabling this database installs the cifs_mount and cifs_umount scripts.",
                                "You can load games from a CIFS/SMB share on your NAS or PC, mounted on /media/fat/cifs.",
                                " ",
                                "You can run cifs_mount and cifs_umount from MiSTer's Scripts folder.",
                                "You must manually supply your own cifs_mount.ini with your share settings (SERVER, SHARE, USERNAME, PASSWORD), where only SERVER is mandatory.",
                                "MiSTer looks for games in /media/fat/cifs before /media/fat/games, so lay the share out like the games folder.",
                                'Add MOUNT_AT_BOOT="true" to cifs_mount.ini and run cifs_mount once to mount the share on every boot.',
                                " ",
                                "Maintainer: MiSTer-devel",
                            ],
                        }],
                    }
                },
                {
                    "title": "# MiSTer DVD",
                    "description": "{MultiDatabases/mister-dvd:enabled} DVD-Video, VCD and SVCD player",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id("MultiDatabases/mister-dvd", "MiSTer DVD", on_success=lambda then: [
                            {"type": "mister_ini_del", "immediate": True, "variable": "MultiDatabases/mister-dvd",
                             "target": {"DVD": {"main": "MiSTer_DVDcss"}}},
                            *then,
                        ]),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/mister-dvd",
                            "MiSTer DVD",
                            [
                                "MiSTer DVD is an FPGA DVD-Video player.",
                                "You can launch the DVD core from MiSTer's Other folder.",
                                " ",
                                "MiSTer DVD requires your own DVD, VCD, SVCD or ISO media.",
                                "Physical discs require a USB DVD drive connected to your MiSTer.",
                                " ",
                                "Maintainer: owenb321",
                            ],
                            [
                                {"type": "mister_ini_add", "variable": "MultiDatabases/mister-dvd",
                                 "target": {"DVD": {"main": "MiSTer_DVDcss"}}},
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "MiSTer DVD",
                            "text": [
                                "MiSTer DVD is an FPGA DVD-Video player.",
                                " ",
                                "Enabling this database installs the DVD core and custom MiSTer Main.",
                                "You can play decrypted DVD ISOs, VCDs and SVCDs.",
                                " ",
                                "You can launch the DVD core from MiSTer's Other folder.",
                                "Physical DVDs and encrypted ISOs use the custom MiSTer Main selected in MiSTer.ini.",
                                "You must manually supply your own DVD, VCD, SVCD or ISO media, and a USB DVD drive for physical discs.",
                                " ",
                                "Maintainer: owenb321",
                            ],
                        }],
                    }
                },
                {
                    "title": "# MiSTer Monitor",
                    "description": "{chipster6502/MiSTer_monitor_DB:enabled} Live game art on a separate screen",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id(
                            "chipster6502/MiSTer_monitor_DB", "MiSTer Monitor"),
                        "ok": _try_toggle_with_user_dependency(
                            "chipster6502/MiSTer_monitor_DB",
                            "MiSTer Monitor",
                            [
                                "MiSTer Monitor shows your MiSTer's live status on a separate screen.",
                                "Check the chipster6502/MiSTer_monitor repository at GitHub to learn which screen to get and how to set it up.",
                                " ",
                                "If you're installing MiSTer Monitor for the first time, run MiSTer_Monitor from the Scripts menu once after Update All finishes.",
                                " ",
                                "Maintainer: chipster6502",
                            ],
                            when_enabled=_offer_mister_monitor_artwork_dbs(),
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "MiSTer Monitor",
                            "text": [
                                "MiSTer Monitor shows your MiSTer's live status on a separate screen.",
                                "You must get a compatible screen; the chipster6502/MiSTer_monitor repository at GitHub explains which one to get and how to set it up.",
                                " ",
                                "Enabling this database installs the monitor server, its launcher and uninstall scripts, RetroAchievements helpers, and the firmware updates your display installs over WiFi.",
                                "You can watch the loaded game's artwork, RetroAchievements progress, and live system stats in real time.",
                                " ",
                                "If you're installing MiSTer Monitor for the first time, run MiSTer_Monitor from the Scripts menu once after Update All finishes.",
                                " ",
                                "Maintainer: chipster6502",
                            ],
                        }],
                    }
                },
                {
                    "title": "# MiSTer Hi-Fi",
                    "description": "{MultiDatabases/mister-hifi:enabled} MP3, FLAC and Audio CD player",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id(
                            "MultiDatabases/mister-hifi", "MiSTer Hi-Fi"),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/mister-hifi",
                            "MiSTer Hi-Fi",
                            [
                                "MiSTer Hi-Fi is a controller-first music player.",
                                "You can launch MiSTer Hi-Fi from MiSTer's Scripts folder.",
                                " ",
                                "MiSTer Hi-Fi requires your own music or internet radio stream URLs.",
                                "It plays music from the SD card, USB drives, SMB shares and Plex, Jellyfin or Emby servers.",
                                "You browse drives inside MiSTer Hi-Fi, which opens at the root of each one, and set up shares, servers and radio streams in the Source Settings of its Web Remote.",
                                "Audio CD playback requires an optical drive connected to your MiSTer.",
                                " ",
                                "Maintainer: Anime0t4ku",
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "MiSTer Hi-Fi",
                            "text": [
                                "MiSTer Hi-Fi is a controller-first music player.",
                                " ",
                                "Enabling this database installs the MiSTer Hi-Fi player, its launcher, and configuration templates for SMB shares, Plex, Jellyfin, Emby and internet radio.",
                                "You can play MP3, FLAC, WAV, Ogg Vorbis and M4A files, M3U playlists, Audio CDs and CD images, and stream from SMB shares, Plex, Jellyfin, Emby and internet radio, with album artwork, visualizers, a 5-band equalizer and OLED mode.",
                                "Audio CD playback requires an optical drive connected to your MiSTer.",
                                " ",
                                "You can launch MiSTer Hi-Fi from MiSTer's Scripts folder.",
                                "You must manually add the music you want to play, or set up your shares, servers or radio streams.",
                                " ",
                                "Maintainer: Anime0t4ku",
                            ],
                        }],
                    }
                },
                {
                    "title": "# MiSTerFin",
                    "description": "{MultiDatabases/misterfin:enabled} Jellyfin media client",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id(
                            "MultiDatabases/misterfin", "MiSTerFin"),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/misterfin",
                            "MiSTerFin",
                            [
                                "MiSTerFin is a Jellyfin media client.",
                                "You can launch MiSTerFin from MiSTer's Scripts folder.",
                                " ",
                                "MiSTerFin requires your own Jellyfin server.",
                                "Copy the installed jellyfin.conf.example, write your server URL into it, and save it as:",
                                "misterfin/jellyfin.conf",
                                "MiSTerFin then shows a Quick Connect code you enter in Jellyfin from another device.",
                                " ",
                                "Maintainer: puddingstudio",
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "MiSTerFin",
                            "text": [
                                "MiSTerFin is a Jellyfin media client.",
                                " ",
                                "Enabling this database installs the MiSTerFin client, its bundled media player, launcher, fonts and assets.",
                                "You can browse and play your Jellyfin library on MiSTer, with the video transcoded by your own server.",
                                " ",
                                "You can launch MiSTerFin from MiSTer's Scripts folder.",
                                "You must manually supply your own jellyfin.conf with your server URL, then sign in on screen with a Quick Connect code.",
                                "Leave MiSTerFin's built-in updater alone, since the next Update All run restores the version this database installs.",
                                " ",
                                "Maintainer: puddingstudio",
                            ],
                        }],
                    }
                },
                {
                    "title": "# Disc Tools",
                    "description": "{MultiDatabases/disc-tools:enabled} Rip and burn CDs on your MiSTer",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id(
                            "MultiDatabases/disc-tools", "Disc Tools"),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/disc-tools",
                            "Disc Tools",
                            [
                                "Disc Tools is a disc ripping and burning utility.",
                                "You can launch Disc Tools from MiSTer's Scripts folder.",
                                " ",
                                "Disc Tools requires an optical drive connected to your MiSTer.",
                                "Burning also requires writable discs; a used CD-RW is erased before burning.",
                                " ",
                                "Maintainer: Anime0t4ku",
                            ],
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "Disc Tools",
                            "text": [
                                "Disc Tools is a disc ripping and burning utility.",
                                " ",
                                "Enabling this database installs the Disc Tools application, its launcher, and the cdrdao, cue2toc, toc2cue, chdman and xorriso helper binaries.",
                                "You can rip physical CDs to BIN/CUE or CHD, burn BIN/CUE and CHD images, and build and burn ISO9660/Joliet data discs for MSU1 and MD+ sets.",
                                "Rips are read in raw DAO mode, so mixed-mode discs and CD audio tracks are preserved.",
                                " ",
                                "You can launch Disc Tools from MiSTer's Scripts folder.",
                                "You must manually supply an optical drive, and writable discs for burning.",
                                "CHD conversion runs on MiSTer's ARM CPU, where it can take longer than the rip or burn itself.",
                                " ",
                                "Maintainer: Anime0t4ku",
                            ],
                        }],
                    }
                },
                {
                    "title": "# Shmup Deck",
                    "description": "{MultiDatabases/shmup-deck:enabled} Launch shmups from your phone",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id("MultiDatabases/shmup-deck", "Shmup Deck"),
                        "ok": _try_toggle_with_user_dependency(
                            "MultiDatabases/shmup-deck",
                            "Shmup Deck",
                            [
                                "Shmup Deck is a flyer-wall launcher for shoot 'em ups, served from your MiSTer to your phone.",
                                "Your MiSTer must be connected to the same network as your phone.",
                                " ",
                                "WARNING: Shmup Deck keeps a runtime on at all times on MiSTer's ARM processor, using about 14 to 18 MB of the ~500 MB of RAM available to Linux, and up to 25 MB while it rescans your games.",
                                "This can affect the performance of other programs and even cores.",
                                " ",
                                "Run the shmup_deck script once from MiSTer's Scripts folder to start the service and register it at boot, then open http://shmupdeck.local on your phone.",
                                " ",
                                "Maintainer: searchsolved",
                            ],
                            alert_level="red",
                        ),
                        "info": [{
                            "ui": "message",
                            "header": "Shmup Deck",
                            "text": [
                                "Shmup Deck is a flyer-wall launcher for shoot 'em ups, served from your MiSTer to your phone.",
                                "Your MiSTer must be connected to the same network as your phone.",
                                " ",
                                "Enabling this database installs the Shmup Deck service, its web app, and its launcher.",
                                "You can browse more than 300 arcade shooters as a flyer wall on your phone and tap one to load it on your MiSTer, with shareable decks, play statistics, and a checklist of the MRAs, cores and ROM zips each game still needs.",
                                " ",
                                "Run the shmup_deck script once from MiSTer's Scripts folder to start the service and register it at boot, then open http://shmupdeck.local on your phone.",
                                " ",
                                "Maintainer: searchsolved",
                            ],
                        }],
                    }
                },
                {
                    "title": "# tty2oled Add-on script",
                    "description": "{tty2oled_files_downloader:enabled} Core art on an Arduino display",
                    "actions": {
                        "uninstall": uninstall_db_action(
                            "tty2oled_files_downloader", "tty2oled_files", "tty2oled Add-on script"),
                        "ok": [{"type": "rotate_variable", "target": "tty2oled_files_downloader"}],
                    }
                },
                {
                    "title": "# i2c2oled Add-on script",
                    "description": "{i2c2oled_files_downloader:enabled} Core art on a tiny i2c display",
                    "actions": {
                        "uninstall": uninstall_db_action(
                            "i2c2oled_files_downloader", "i2c2oled_files", "i2c2oled Add-on script"),
                        "ok": [{"type": "rotate_variable", "target": "i2c2oled_files_downloader"}],
                    }
                },
                {
                    "title": "# RetroSpy utility",
                    "description": "{retrospy/retrospy-MiSTer:enabled} Live controller input viewer",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id(
                            "retrospy/retrospy-MiSTer", "RetroSpy utility"),
                        "ok": [{"type": "rotate_variable", "target": "retrospy/retrospy-MiSTer"}],
                    }
                }
            ]
        },
        "frontends_menu": {
            "type": "dialog_sub_menu_info",
            "header": "Frontends",
            "on_idle": _calculate_stock_mister_ui_active_effects(),
            "text": [
                "Frontends replace the whole MiSTer menu with a console-like UI: graphical views to browse your systems and games, with artwork and boxart instead of plain file lists.",
            ],
            "variables": {
                "degauss": {"group": "db", "default": "false", "values": ["false", "true"]},
            },
            "entries": [
                {
                    "title": "# Stock MiSTer UI",
                    "description": "{stock_mister_ui_active:enabled} The standard MiSTer menu",
                    "actions": {
                        "ok": _select_stock_mister_ui(),
                        "info": [{
                            "ui": "message",
                            "header": "Stock MiSTer UI",
                            "text": [
                                "The official MiSTer menu, and the only one maintained",
                                "at the MiSTer-devel organization.",
                                " ",
                                "Frontends replace it with their own builds of MiSTer Main,",
                                "maintained by their authors. Turning this On switches them Off.",
                                " ",
                                "Maintainer: Sorgelig",
                            ],
                        }],
                    },
                },
                {
                    "title": "# Zaparoo Frontend",
                    "description": "{zaparoo_frontend_active:enabled} Customizable hub to browse your games",
                    "actions": {
                        "ok": _try_toggle_zaparoo_frontend(),
                        "info": [{
                            "ui": "message",
                            "header": "Zaparoo Frontend",
                            "text": [
                                "Replaces the MiSTer menu with the Zaparoo Frontend, which runs",
                                "on Zaparoo's own MiSTer Main build (zaparoo/MiSTer_Zaparoo).",
                                " ",
                                "On: Update All sets main=zaparoo/MiSTer_Zaparoo in MiSTer.ini.",
                                "Off: it removes that line and the stock menu returns.",
                                " ",
                                "Requires Zaparoo from Tools & Scripts. Only one frontend can be On.",
                                " ",
                                "Maintainer: wizzo",
                            ],
                        }],
                    }
                },
                {
                    "title": "# Degauss",
                    "description": "{degauss_frontend_active:enabled} Enrich your setup with themes and views",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id(
                            "degauss",
                            "Degauss",
                            on_success=lambda then: _uninstall_frontend_cleanup_effects(_DEGAUSS_FRONTEND, then),
                        ),
                        "ok": _try_toggle_degauss_frontend(),
                        "info": [{
                            "ui": "message",
                            "header": "Degauss",
                            "text": [
                                "Frontend that browses the games on your card with artwork and",
                                "metadata. Installs degauss/MiSTer_Degauss, Scripts/degauss.sh",
                                "and Scripts/.config/degauss.",
                                " ",
                                "On: Update All sets main=degauss/MiSTer_Degauss in MiSTer.ini.",
                                "Off: it removes that line and the stock menu returns.",
                                " ",
                                "Only one frontend can be On.",
                                " ",
                                "Maintainer: giancarloerra",
                            ],
                        }],
                    }
                },
            ]
        },
        "extra_content_menu": {
            "type": "dialog_sub_menu_toggle_info",
            "header": "Extra Content",
            "formatters": {
                "rannysnice_wallpapers_filter": {"ar16-9": "16x9", "ar4-3": "4x3", "all": "all"},
                "multi_db_status": {"false": "", "true": "All On. "},
            },
            "variables": {
                "Ranny-Snice/Ranny-Snice-Wallpapers": {"group": "db", "default": "false", "values": ["false", "true"]},
                "uberyoji_mister_boot_roms_mgl": {"group": "db", "default": "false", "values": ["false", "true"]},
                "rannysnice_wallpapers_filter": {"group": "rannysnice_wallpapers", "default": "ar16-9", "values": ["ar16-9", "ar4-3", "all"]},
            },
            "entries": [
                {
                    "title": "# BIOS Database",
                    "description": "{bios_getter:enabled} BIOS files for your systems",
                    "actions": {
                        "uninstall": uninstall_db_action("bios_getter", "bios_db", "BIOS Database"),
                        "ok": [_roms_copyright_notice('bios_getter')],
                        "toggle": [_roms_copyright_notice('bios_getter')],
                    }
                },
                {
                    "title": "# Arcade ROMs Database",
                    "description": "{arcade_roms_db_downloader:enabled} ROMs for Arcade Cores",
                    "actions": {
                        "ok": [{"type": "navigate", "target": "arcade_roms_database_menu"}],
                        "toggle": [_roms_copyright_notice('arcade_roms_db_downloader')],
                    }
                },
                {
                    "title": "# Game Artwork DBs",
                    "description": "{chipster6502_artwork_kinds_general_selector:multi_db_status}Box Art, Screenshots & Title Screens",
                    "actions": {
                        "ok": [{"type": "navigate", "target": "game_artwork_db_menu"}],
                        "info": [{
                            "ui": "message",
                            "header": "About Game Artwork DBs",
                            "text": [
                                "These databases install box art, screenshots and title screens for use by MiSTer Monitor and compatible frontends.",
                                " ",
                                "They avoid the need to scrape artwork by installing ready-to-use images directly on your MiSTer.",
                                " ",
                                "The collection is curated and optimized for MiSTer.",
                                " ",
                                "Maintainer: chipster6502",
                            ],
                        }],
                    }
                },
                {
                    "title": "# Game Manuals (EN) DBs",
                    "description": "{ajgowans_manuals_dbs_general_selector:multi_db_status}In-Game PDFs",
                    "actions": {
                        "ok": [_manuals_early_access_notice("game_manuals_en_db_menu")],
                        "info": [{
                            "ui": "message",
                            "header": "About Game Manuals (EN) DBs",
                            "text": [
                                "These databases install English-language game manuals for supported systems.",
                                " ",
                                "While playing a game, open the in-game OSD to view its installed manual.",
                                " ",
                                "Maintainer: Moondandy",
                            ],
                        }],
                    }
                },
                {
                    "title": "# Ranny Snice Wallpapers",
                    "description": "{Ranny-Snice/Ranny-Snice-Wallpapers:enabled} Wallpapers for {rannysnice_wallpapers_filter} screens",
                    "actions": {
                        "ok": [{"type": "navigate", "target": "rannysnice_wallpapers_menu"}],
                        "toggle": [{"type": "rotate_variable", "target": "Ranny-Snice/Ranny-Snice-Wallpapers"}],
                    }
                },
                {
                    "title": "# Anime0t4ku Wallpapers",
                    "description": "",
                    "actions": {
                        "ok": [{"type": "navigate", "target": "anime0t4ku_wallpapers_menu"}],
                    }
                },
                {
                    "title": "# Uberyoji Boot ROMs",
                    "description": "{uberyoji_mister_boot_roms_mgl:enabled} Boot ROMs for popular consoles",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id(
                            "uberyoji_mister_boot_roms_mgl", "Uberyoji Boot ROMs"),
                        "ok": [{"type": "rotate_variable", "target": "uberyoji_mister_boot_roms_mgl"}],
                        "toggle": [{"type": "rotate_variable", "target": "uberyoji_mister_boot_roms_mgl"}],
                        "info": [{
                            "ui": "message",
                            "header": "Uberyoji Boot ROMs",
                            "text": [
                                "This database installs custom boot ROMs for supported console cores and matching MGL launchers in MiSTer's _Console (autoboot) folder.",
                                "Open a launcher from that folder to start its core with the custom boot ROM.",
                                "These are not BIOS replacements; they are regular ROMs launched automatically through the MGL files.",
                                " ",
                                "Maintainer: uberyoji",
                            ],
                        }],
                    }
                },
            ]
        },
        "game_artwork_db_menu": {
            "type": "dialog_sub_menu",
            "header": "Game Artwork DBs",
            "text": ["These DBs install game images that frontends and other tools can use."],
            "formatters": {
                "artwork_kinds_selector_title": {
                    "false": "Select All",
                    "true": "Select None",
                },
                "select_all_artwork_kinds_toggle": {
                    "false": "",
                    "true": "All Selected. ",
                },
                "artwork_box_art_summary": {
                    "none": "",
                    "mixed": "Mixed Styles | ",
                    "box2d": "2D Boxes | ",
                    "box3d": "3D Boxes | ",
                    "mixrbv2": "Box + Screenshot | ",
                },
            },
            "variables": {
                "chipster6502_artwork_kinds_general_selector": {"default": "false", "values": ["false", "true"]},
                "chipster6502_artwork_screenshots_selected_count": {"default": "0"},
                "chipster6502_artwork_titles_selected_count": {"default": "0"},
            },
            "entries": [
                {
                    "title": " {chipster6502_artwork_kinds_general_selector:artwork_kinds_selector_title}",
                    "description": f"{{chipster6502_artwork_kinds_general_selector:select_all_artwork_kinds_toggle}}{_artwork_kinds_images()} images | {_rounded_up_gb(_artwork_kinds_installed_bytes())}GB total",
                    "actions": {"ok": _try_select_all_chipster6502_artwork_kinds()},
                },
                {},
                {
                    "title": "# Box Art",
                    "description": "{chipster6502_artwork_selected_style:artwork_box_art_summary}{chipster6502_artwork_selected_count} selected",
                    "actions": {"ok": [{"type": "navigate", "target": "game_artwork_box_art_db_menu"}]},
                },
                {
                    "title": "# Screenshots",
                    "description": "{chipster6502_artwork_screenshots_selected_count} selected",
                    "actions": {"ok": [{"type": "navigate", "target": "game_artwork_screenshots_db_menu"}]},
                },
                {
                    "title": "# Title Screens",
                    "description": "{chipster6502_artwork_titles_selected_count} selected",
                    "actions": {"ok": [{"type": "navigate", "target": "game_artwork_titles_db_menu"}]},
                },
            ]
        },
        "game_artwork_screenshots_db_menu": _artwork_pack_menu("screenshots"),
        "game_artwork_titles_db_menu": _artwork_pack_menu("titles"),
        "game_artwork_box_art_db_menu": {
            "type": "dialog_sub_menu_toggle",
            "header": "Box Art",
            "text": [
                "Box images of each game, in the style you choose for each system.",
                "Installed in docs/<SYSTEM>/Artwork/.",
            ],
            "formatters": {
                "chipster6502_artwork_dbs_general_selector_title": {
                    "false": "Select All",
                    "true": "Select None",
                },
                "select_all_artwork_toggle": {
                    "false": "",
                    "true": "All Selected. ",
                },
                "artwork_style": {
                    "box2d": "2D Boxes",
                    "box3d": "3D Boxes",
                    "mixrbv2": "Box + Screenshot",
                },
                "artwork_selected_style": {
                    "none": "No DBs selected",
                    "mixed": "Mixed",
                    "box2d": "2D Boxes",
                    "box3d": "3D Boxes",
                    "mixrbv2": "Box + Screenshot",
                },
            },
            "variables": {
                "chipster6502_artwork_dbs_general_selector": {"group": "store", "default": "false", "values": ["false", "true"]},
                "chipster6502_artwork_default_style": {"default": "box2d", "values": ["box2d", "box3d", "mixrbv2"]},
                "chipster6502_artwork_selected_style": {"default": "none", "values": ["none", "mixed", "box2d", "box3d", "mixrbv2"]},
                "chipster6502_artwork_selected_count": {"default": "0"},
                "chipster6502_artwork_has_selected_dbs": {"default": "false", "values": ["false", "true"]},
                **_artwork_db_variables(),
                **_artwork_style_variables(),
            },
            "entries": [
                {
                    "title": " {chipster6502_artwork_dbs_general_selector:chipster6502_artwork_dbs_general_selector_title}",
                    "description": f"{{chipster6502_artwork_dbs_general_selector:select_all_artwork_toggle}}23658 images | {_rounded_up_gb(_ALL_CHIPSTER6502_ARTWORK_ESTIMATED_BYTES)}GB total",
                    "actions": {
                        "uninstall_all": uninstall_db_action_artwork(
                            list(_artwork_db_variables()),
                            "All Artwork Databases",
                            on_success=lambda then: [
                                {"type": "select_all_chipster6502_artwork_dbs", "action": "unapply"},
                                *then,
                            ],
                        ),
                        "ok": _try_select_all_chipster6502_artwork_dbs(),
                    }
                },
                {},
                {
                    "title": "# Style for Selected DBs",
                    "description": "{chipster6502_artwork_selected_style:artwork_selected_style} | {chipster6502_artwork_selected_count} selected",
                    "actions": {"ok": [_artwork_bulk_style_picker()]},
                },
                {},
                *_artwork_db_entries(),
            ]
        },
        "game_manuals_en_db_menu": {
            "type": "dialog_sub_menu_toggle",
            "header": "Game Manuals (EN) DBs",
            "text": [
                "English-language game manuals, as PDF files.",
                "Installed in docs/<SYSTEM>/.",
            ],
            "formatters": {
                "ajgowans_manuals_dbs_general_selector_title": {
                    "false": "Select All",
                    "true": "Select None",
                },
                "select_all_toggle": {
                    "false": "",
                    "true": "All Selected. ",
                }
            },
            "variables": {
                "ajgowans_manuals_dbs_general_selector": {"group": "store", "default": "false", "values": ["false", "true"]},
                **_manual_db_variables(),
            },
            "entries": [
                {
                    "title": " {ajgowans_manuals_dbs_general_selector:ajgowans_manuals_dbs_general_selector_title}",
                    "description": "{ajgowans_manuals_dbs_general_selector:select_all_toggle}8192 files | 20.9GB total",
                    "actions": {
                        "uninstall_all": uninstall_db_action_manuals(
                            list(_manual_db_variables()),
                            "All Manuals Databases",
                            on_success=lambda then: [
                                {"type": "select_all_ajgowans_manuals_dbs", "action": "unapply"},
                                *then,
                            ],
                        ),
                        "ok": _try_select_all_ajgowans_manuals_dbs(),
                    }
                },
                {},
                {
                    "title": "# 3DO",
                    "description": "{ajgowans/manualsdb-3do:enabled} 133 | 311MB",
                    "actions": _manual_db_actions("ajgowans/manualsdb-3do", "3DO Manuals"),
                },
                {
                    "title": "# Arcadia 2001",
                    "description": "{ajgowans/manualsdb-arcadia2001:enabled} 47",
                    "actions": _manual_db_actions("ajgowans/manualsdb-arcadia2001", "Arcadia 2001 Manuals"),
                },
                {
                    "title": "# Atari 2600",
                    "description": "{ajgowans/manualsdb-atari2600:enabled} 490 | 445MB",
                    "actions": _manual_db_actions("ajgowans/manualsdb-atari2600", "Atari 2600 Manuals"),
                },
                {
                    "title": "# Atari 5200",
                    "description": "{ajgowans/manualsdb-atari5200:enabled} 77",
                    "actions": _manual_db_actions("ajgowans/manualsdb-atari5200", "Atari 5200 Manuals"),
                },
                {
                    "title": "# Atari 7800",
                    "description": "{ajgowans/manualsdb-atari7800:enabled} 61",
                    "actions": _manual_db_actions("ajgowans/manualsdb-atari7800", "Atari 7800 Manuals"),
                },
                {
                    "title": "# Atari Lynx",
                    "description": "{ajgowans/manualsdb-atarilynx:enabled} 75",
                    "actions": _manual_db_actions("ajgowans/manualsdb-atarilynx", "Atari Lynx Manuals"),
                },
                {
                    "title": "# Atari XEGS",
                    "description": "{ajgowans/manualsdb-atarixegs:enabled} 31",
                    "actions": _manual_db_actions("ajgowans/manualsdb-atarixegs", "Atari XEGS Manuals"),
                },
                {
                    "title": "# AVision",
                    "description": "{ajgowans/manualsdb-avision:enabled} 5",
                    "actions": _manual_db_actions("ajgowans/manualsdb-avision", "AVision Manuals"),
                },
                {
                    "title": "# Bally Astrocade",
                    "description": "{ajgowans/manualsdb-ballyastrocade:enabled} 41",
                    "actions": _manual_db_actions("ajgowans/manualsdb-ballyastrocade", "Bally Astrocade Manuals"),
                },
                {
                    "title": "# BBC Bridge",
                    "description": "{ajgowans/manualsdb-bbcbridge:enabled} 3",
                    "actions": _manual_db_actions("ajgowans/manualsdb-bbcbridge", "BBC Bridge Manuals"),
                },
                {
                    "title": "# CD-i",
                    "description": "{ajgowans/manualsdb-cdi:enabled} 65",
                    "actions": _manual_db_actions("ajgowans/manualsdb-cdi", "CD-i Manuals"),
                },
                {
                    "title": "# Channel F",
                    "description": "{ajgowans/manualsdb-channelf:enabled} 30",
                    "actions": _manual_db_actions("ajgowans/manualsdb-channelf", "Channel F Manuals"),
                },
                {
                    "title": "# ColecoVision",
                    "description": "{ajgowans/manualsdb-colecovision:enabled} 138",
                    "actions": _manual_db_actions("ajgowans/manualsdb-colecovision", "ColecoVision Manuals"),
                },
                {
                    "title": "# CreatiVision",
                    "description": "{ajgowans/manualsdb-creativision:enabled} 19",
                    "actions": _manual_db_actions("ajgowans/manualsdb-creativision", "CreatiVision Manuals"),
                },
                {
                    "title": "# FDS",
                    "description": "{ajgowans/manualsdb-fds:enabled} 3",
                    "actions": _manual_db_actions("ajgowans/manualsdb-fds", "FDS Manuals"),
                },
                {
                    "title": "# Game & Watch",
                    "description": "{ajgowans/manualsdb-gameandwatch:enabled} 48",
                    "actions": _manual_db_actions("ajgowans/manualsdb-gameandwatch", "Game & Watch Manuals"),
                },
                {
                    "title": "# Game Boy",
                    "description": "{ajgowans/manualsdb-gameboy:enabled} 441 | 1.3GB",
                    "actions": _manual_db_actions(
                        "ajgowans/manualsdb-gameboy",
                        "Game Boy Manuals",
                        _try_toggle_big_manual_db(
                            "ajgowans/manualsdb-gameboy", "Game Boy Manuals", "441", "1.3 GB"),
                    ),
                },
                {
                    "title": "# Game Gear",
                    "description": "{ajgowans/manualsdb-gamegear:enabled} 202 | 601MB",
                    "actions": _manual_db_actions("ajgowans/manualsdb-gamegear", "Game Gear Manuals"),
                },
                {
                    "title": "# Game.com",
                    "description": "{ajgowans/manualsdb-gamedotcom:enabled} 22",
                    "actions": _manual_db_actions("ajgowans/manualsdb-gamedotcom", "Game.com Manuals"),
                },
                {
                    "title": "# GBA",
                    "description": "{ajgowans/manualsdb-gba:enabled} 742 | 3.1GB",
                    "actions": _manual_db_actions(
                        "ajgowans/manualsdb-gba",
                        "GBA Manuals",
                        _try_toggle_big_manual_db(
                            "ajgowans/manualsdb-gba", "GBA Manuals", "742", "3.1 GB"),
                    ),
                },
                {
                    "title": "# Game Boy Color",
                    "description": "{ajgowans/manualsdb-gbc:enabled} 308 | 1.2GB",
                    "actions": _manual_db_actions(
                        "ajgowans/manualsdb-gbc",
                        "Game Boy Color Manuals",
                        _try_toggle_big_manual_db(
                            "ajgowans/manualsdb-gbc", "Game Boy Color Manuals", "308", "1.2 GB"),
                    ),
                },
                {
                    "title": "# Intellivision",
                    "description": "{ajgowans/manualsdb-intellivision:enabled} 148",
                    "actions": _manual_db_actions("ajgowans/manualsdb-intellivision", "Intellivision Manuals"),
                },
                {
                    "title": "# Jaguar",
                    "description": "{ajgowans/manualsdb-jaguar:enabled} 60",
                    "actions": _manual_db_actions("ajgowans/manualsdb-jaguar", "Jaguar Manuals"),
                },
                {
                    "title": "# Jaguar CD",
                    "description": "{ajgowans/manualsdb-jaguarcd:enabled} 18",
                    "actions": _manual_db_actions("ajgowans/manualsdb-jaguarcd", "Jaguar CD Manuals"),
                },
                {
                    "title": "# LCD Handhelds",
                    "description": "{ajgowans/manualsdb-lcdhandhelds:enabled} 3",
                    "actions": _manual_db_actions("ajgowans/manualsdb-lcdhandhelds", "LCD Handhelds Manuals"),
                },
                {
                    "title": "# Loopy",
                    "description": "{ajgowans/manualsdb-loopy:enabled} 1",
                    "actions": _manual_db_actions("ajgowans/manualsdb-loopy", "Loopy Manuals"),
                },
                {
                    "title": "# Mega Drive",
                    "description": "{ajgowans/manualsdb-megadrive:enabled} 635 | 1.7GB",
                    "actions": _manual_db_actions(
                        "ajgowans/manualsdb-megadrive",
                        "Mega Drive Manuals",
                        _try_toggle_big_manual_db(
                            "ajgowans/manualsdb-megadrive", "Mega Drive Manuals", "635", "1.7 GB"),
                    ),
                },
                {
                    "title": "# N64",
                    "description": "{ajgowans/manualsdb-n64:enabled} 304 | 747MB",
                    "actions": _manual_db_actions("ajgowans/manualsdb-n64", "N64 Manuals"),
                },
                {
                    "title": "# Neo Geo AES",
                    "description": "{ajgowans/manualsdb-neogeoaes:enabled} 46",
                    "actions": _manual_db_actions("ajgowans/manualsdb-neogeoaes", "Neo Geo AES Manuals"),
                },
                {
                    "title": "# Neo Geo CD",
                    "description": "{ajgowans/manualsdb-neogeocd:enabled} 40",
                    "actions": _manual_db_actions("ajgowans/manualsdb-neogeocd", "Neo Geo CD Manuals"),
                },
                {
                    "title": "# NES",
                    "description": "{ajgowans/manualsdb-nes:enabled} 759 | 961MB",
                    "actions": _manual_db_actions("ajgowans/manualsdb-nes", "NES Manuals"),
                },
                {
                    "title": "# Neo Geo Pocket",
                    "description": "{ajgowans/manualsdb-ngp:enabled} 3",
                    "actions": _manual_db_actions("ajgowans/manualsdb-ngp", "Neo Geo Pocket Manuals"),
                },
                {
                    "title": "# Neo Geo Pocket Color",
                    "description": "{ajgowans/manualsdb-ngpc:enabled} 28",
                    "actions": _manual_db_actions("ajgowans/manualsdb-ngpc", "Neo Geo Pocket Color Manuals"),
                },
                {
                    "title": "# Odyssey 2",
                    "description": "{ajgowans/manualsdb-odyssey2:enabled} 79",
                    "actions": _manual_db_actions("ajgowans/manualsdb-odyssey2", "Odyssey 2 Manuals"),
                },
                {
                    "title": "# PocketStation",
                    "description": "{ajgowans/manualsdb-pocketstation:enabled} 1",
                    "actions": _manual_db_actions("ajgowans/manualsdb-pocketstation", "PocketStation Manuals"),
                },
                {
                    "title": "# Pokemon Mini",
                    "description": "{ajgowans/manualsdb-pokemonmini:enabled} 7",
                    "actions": _manual_db_actions("ajgowans/manualsdb-pokemonmini", "Pokemon Mini Manuals"),
                },
                {
                    "title": "# PSX",
                    "description": "{ajgowans/manualsdb-psx:enabled} 1295 | 6.1GB",
                    "actions": _manual_db_actions(
                        "ajgowans/manualsdb-psx",
                        "PSX Manuals",
                        _try_toggle_big_manual_db(
                            "ajgowans/manualsdb-psx", "PSX Manuals", "1295", "6.1 GB"),
                    ),
                },
                {
                    "title": "# Pyuuta Jr",
                    "description": "{ajgowans/manualsdb-pyuutajr:enabled} 9",
                    "actions": _manual_db_actions("ajgowans/manualsdb-pyuutajr", "Pyuuta Jr Manuals"),
                },
                {
                    "title": "# RCA Studio II",
                    "description": "{ajgowans/manualsdb-rcastudio:enabled} 16",
                    "actions": _manual_db_actions("ajgowans/manualsdb-rcastudio", "RCA Studio II Manuals"),
                },
                {
                    "title": "# Sega 32X",
                    "description": "{ajgowans/manualsdb-sega32x:enabled} 32",
                    "actions": _manual_db_actions("ajgowans/manualsdb-sega32x", "Sega 32X Manuals"),
                },
                {
                    "title": "# Sega CD",
                    "description": "{ajgowans/manualsdb-segacd:enabled} 154",
                    "actions": _manual_db_actions("ajgowans/manualsdb-segacd", "Sega CD Manuals"),
                },
                {
                    "title": "# Sega Saturn",
                    "description": "{ajgowans/manualsdb-segasaturn:enabled} 265 | 603MB",
                    "actions": _manual_db_actions(
                        "ajgowans/manualsdb-segasaturn",
                        "Sega Saturn Manuals",
                        _try_toggle_big_manual_db(
                            "ajgowans/manualsdb-segasaturn", "Sega Saturn Manuals", "265", "603 MB"),
                    ),
                },
                {
                    "title": "# Sega SG-1000",
                    "description": "{ajgowans/manualsdb-segasg1000:enabled} 12",
                    "actions": _manual_db_actions("ajgowans/manualsdb-segasg1000", "Sega SG-1000 Manuals"),
                },
                {
                    "title": "# SMS",
                    "description": "{ajgowans/manualsdb-sms:enabled} 202 | 540MB",
                    "actions": _manual_db_actions("ajgowans/manualsdb-sms", "SMS Manuals"),
                },
                {
                    "title": "# SNES",
                    "description": "{ajgowans/manualsdb-snes:enabled} 797 | 1.6GB",
                    "actions": _manual_db_actions(
                        "ajgowans/manualsdb-snes",
                        "SNES Manuals",
                        _try_toggle_big_manual_db(
                            "ajgowans/manualsdb-snes", "SNES Manuals", "797", "1.6 GB"),
                    ),
                },
                {
                    "title": "# Super A'can",
                    "description": "{ajgowans/manualsdb-superacan:enabled} 2",
                    "actions": _manual_db_actions("ajgowans/manualsdb-superacan", "Super A'can Manuals"),
                },
                {
                    "title": "# Supervision",
                    "description": "{ajgowans/manualsdb-supervision:enabled} 64",
                    "actions": _manual_db_actions("ajgowans/manualsdb-supervision", "Supervision Manuals"),
                },
                {
                    "title": "# TurboGrafx-16",
                    "description": "{ajgowans/manualsdb-turbografx16:enabled} 85",
                    "actions": _manual_db_actions("ajgowans/manualsdb-turbografx16", "TurboGrafx-16 Manuals"),
                },
                {
                    "title": "# TurboGrafx CD",
                    "description": "{ajgowans/manualsdb-turbografxcd:enabled} 46",
                    "actions": _manual_db_actions("ajgowans/manualsdb-turbografxcd", "TurboGrafx CD Manuals"),
                },
                {
                    "title": "# VC 4000",
                    "description": "{ajgowans/manualsdb-vc4000:enabled} 47",
                    "actions": _manual_db_actions("ajgowans/manualsdb-vc4000", "VC 4000 Manuals"),
                },
                {
                    "title": "# Vectrex",
                    "description": "{ajgowans/manualsdb-vectrex:enabled} 31",
                    "actions": _manual_db_actions("ajgowans/manualsdb-vectrex", "Vectrex Manuals"),
                },
                {
                    "title": "# Virtual Boy",
                    "description": "{ajgowans/manualsdb-virtualboy:enabled} 21",
                    "actions": _manual_db_actions("ajgowans/manualsdb-virtualboy", "Virtual Boy Manuals"),
                },
                {
                    "title": "# WonderSwan Color",
                    "description": "{ajgowans/manualsdb-wonderswanc:enabled} 1",
                    "actions": _manual_db_actions("ajgowans/manualsdb-wonderswanc", "WonderSwan Color Manuals"),
                },
            ]
        },
        "analogue_pocket_menu": {
            "type": "dialog_sub_menu_toggle",
            "header": "Analogue Pocket",
            "variables": {
                "pocket_firmware_version": {"default": "2.5"},
                "pocket_firmware_update": {"group": ["store", "pocket"], "default": "false", "values": ["false", "true"]},
                "pocket_firmware_update_result_header": {"default": "Update Complete!"},
                "pocket_firmware_update_result_txt": {"default": "OK."},
                "pocket_backup": {"group": ["store", "pocket"], "default": "false", "values": ["false", "true"]},
                "pocket_backup_result_header": {"default": "Update Complete!"},
                "pocket_backup_result_txt": {"default": "OK."},
            },
            "entries": [
                {
                    "title": "# Firmware Update",
                    "description": "{pocket_firmware_update:enabled} Installs firmware {pocket_firmware_version} on your Pocket",
                    "actions": {
                        "ok": [{"type": "navigate", "target": "pocket_firmware_update_menu"}],
                        "toggle": [{"type": "rotate_variable", "target": "pocket_firmware_update"}]
                    }
                },
                {
                    "title": "# Pocket Backup",
                    "description": "{pocket_backup:enabled} Backup saves & other important files",
                    "actions": {
                        "ok": [{"type": "navigate", "target": "pocket_backup_menu"}],
                        "toggle": [{"type": "rotate_variable", "target": "pocket_backup"}]
                    }
                }
            ]
        },
        "pocket_firmware_update_menu": {
            "type": "dialog_sub_menu",
            "header": "Pocket Firmware Update",
            "entries": [
                {
                    "title": "# Run now",
                    "description": "",
                    "actions": {
                        "ok": [
                            {"type": "pocket_firmware_update"},
                            {
                                "ui": "message",
                                "header": "{pocket_firmware_update_result_header}",
                                "text": ["{pocket_firmware_update_result_txt}"]
                            }
                        ]
                    }
                },
                {
                    "title": "# Run always with Update All",
                    "description": "{pocket_firmware_update:enabled}",
                    "actions": {
                        "ok": [{"type": "rotate_variable", "target": "pocket_firmware_update"}]
                    }
                }
            ]
        },
        "pocket_backup_menu": {
            "type": "dialog_sub_menu",
            "header": "Pocket Backup",
            "entries": [
                {
                    "title": "# Run now",
                    "description": "",
                    "actions": {
                        "ok": [
                            {"type": "pocket_backup"},
                            {
                                "ui": "message",
                                "header": "{pocket_backup_result_header}",
                                "text": ["{pocket_backup_result_txt}"]
                            }
                        ]
                    }
                },
                {
                    "title": "# Run always with Update All",
                    "description": "{pocket_backup:enabled}",
                    "actions": {
                        "ok": [{"type": "rotate_variable", "target": "pocket_backup"}]
                    }
                }
            ]
        },
        "system_options_menu": {
            "type": "dialog_sub_menu",
            "header": "System Options",
            "variables": {
                "autoreboot": {"group": ["ua_ini", "store"], "default": "true", "values": ["false", "true"]},
                "countdown_time": {"group": ["ua_ini", "store"], "default": "15", "values": ["15", "4", "60"]},
                "log_viewer": {"group": "store", "default": "true", "values": ["false", "true"]},
                "overscan": {"group": "store", "default": "medium", "values": ["none", "low", "medium", "high", "maximum"]},
                "monochrome_ui": {"group": "store", "default": "false", "values": ["false", "true"]},
                "mirror": {"group": "store", "default": "off", "values": ["off", "andi_br"]},
                "update_linux": {"group": "mister_section", "default": "true", "values": ["true", "false"]},
            },
            "entries": [
                {
                    "title": "# Autoreboot (if needed)",
                    "description": "{autoreboot:onoff}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "autoreboot"}]}
                },
                {
                    "title": "# Linux Updates",
                    "description": "{update_linux:onoff}",
                    "actions": {"ok": _try_toggle_update_linux_with_main_distribution_notice()}
                },
                {
                    "title": "# Countdown Timer",
                    "description": "{countdown_time}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "countdown_time"}]}
                },
                {
                    "title": "# Log Viewer",
                    "description": "Scrollable Screen: {log_viewer:onoff}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "log_viewer"}]}
                },
                {
                    "title": "# Overscan",
                    "description": "{overscan:overscan}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "overscan"}, {"type": "apply_overscan"}]}
                },
                {
                    "title": "# CRT Video Mode",
                    "description": "Select different resolutions",
                    "actions": {"ok": [_crt_warning("system_video_mode_menu")]}
                },
                {
                    "title": "# CRT Screen Position",
                    "description": "Adjust ←↑↓→ the image.",
                    "actions": {"ok": [_crt_warning("system_video_adjust_menu")]}
                },
                {
                    "title": "# Accessibility: Monochrome UI",
                    "description": "{monochrome_ui:onoff}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "monochrome_ui"}, {"type": "apply_theme"}]}
                },
                {
                    "title": "# Mirror",
                    "description": "{mirror}",
                    "actions": {"ok": [{
                        "type": "condition",
                        "variable": "mirror",
                        "off": [{
                            "ui": "confirm",
                            "header": "EXPERIMENTAL MIRROR",
                            "alert_level": "red",
                            "text": [
                                "The 'Andi Brazil' mirror is an experimental mirror.",
                                "If you see some errors at the end of the updates,",
                                "try disabling this option and run the update again.",
                            ],
                            "preselected_action": "No",
                            "actions": [
                                {"title": "Yes", "type": "fixed", "fixed": [
                                    {"type": "rotate_variable", "target": "mirror"},
                                    {"type": "navigate", "target": "back"},
                                ]},
                                {"title": "No", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]},
                            ],
                        }],
                        "andi_br": [{"type": "rotate_variable", "target": "mirror"}],
                    }]}
                },
                {
                    "title": "# Notifications",
                    "description": "Advisories: {advisories_enabled:onoff}, News: {news_enabled:onoff}",
                    "actions": {"ok": [{"type": "navigate", "target": "notifications_menu"}]}
                },
                {
                    "title": "# Database Manager",
                    "description": "Update or uninstall dbs",
                    "actions": {"ok": [{"type": "navigate", "target": "database_manager_menu"}]}
                },
            ]
        },
        "notifications_menu": {
            "type": "dialog_sub_menu_info",
            "header": "Notifications",
            "variables": {
                "advisories_enabled": {"group": "store", "default": "true", "values": ["false", "true"]},
                "news_enabled": {"group": "store", "default": "true", "values": ["false", "true"]},
            },
            "text": [
                "Notifications appear when you enter the Settings Screen, before its main menu.",
            ],
            "entries": [
                {
                    "title": "# Advisories",
                    "description": "{advisories_enabled:onoff}",
                    "actions": {
                        "ok": [{"type": "rotate_variable", "target": "advisories_enabled"}],
                        "info": [{
                            "ui": "message",
                            "header": "Advisories",
                            "text": [
                                "Advisories tell you about something on your system that you may want to act on, like a database that is no longer part of Update All.",
                                " ",
                                "Each one appears every time you enter the Settings Screen, until you dismiss it or what it is about is gone.",
                                " ",
                                "While Advisories are Off, none appears and none is dismissed: they appear once Advisories are back On.",
                            ],
                        }],
                    }
                },
                {
                    "title": "# News",
                    "description": "{news_enabled:onoff}",
                    "actions": {
                        "ok": [{"type": "rotate_variable", "target": "news_enabled"}],
                        "info": [{
                            "ui": "message",
                            "header": "News",
                            "text": [
                                "News tell you what is new in Update All.",
                                " ",
                                "Each one appears once, the first time you enter the Settings Screen after it comes out.",
                                " ",
                                "While News are Off, none appears: the ones you did not see appear once News are back On.",
                            ],
                        }],
                    }
                },
            ]
        },
        "database_manager_menu": {
            "ui": "database_manager",
            "header": "Database Manager",
            "text": [
                "Select a database and pick an action.",
            ],
        },
        "system_video_mode_menu": {
            "type": "dialog_sub_menu",
            "header": "Select CRT Resolution",
            "text": [
                "IMPORTANT: Choose the option that matches your CRT equipment.",
            ],
            "entries": [
                {
                    "title": "# NTSC 60Hz",
                    "description": "America, JP, PH, MN, KR, TW, EH",
                    "actions": {"ok": [{"type": "navigate", "target": "system_video_mode_menu_ntsc"}]}
                },
                {
                    "title": "# PAL 50Hz",
                    "description": "Europe, Asia, Africa, BR, AR, AU, PY, NZ, UY",
                    "actions": {"ok": [{"type": "navigate", "target": "system_video_mode_menu_pal"}]}
                },
            ]
        },
        "system_video_mode_menu_ntsc": {
            "ui": "mister_video_mode",
            "header": "Select NTSC CRT Resolution",
            "text": [
                "Try a video mode:",
            ],
            "resolutions": [
                {"name": "1 720x240", "video_mode": "720,24,65,71,240,4,3,15,13820"},
                {"name": "2 640x240", "video_mode": "640,30,60,70,240,4,4,14,12587"},
                {"name": "3 512x240", "video_mode": "512,32,72,64,240,8,10,4,10690"},
                {"name": "4 352x240", "video_mode": "352,32,24,64,240,8,10,4,7427"},
                {"name": "5 336x240", "video_mode": "336,16,64,32,240,8,10,4,7043"},
                {"name": "6 320x240 a", "video_mode": "320,13,31,52,240,2,3,16,6515"},
                {"name": "7 320x240 b", "video_mode": "320,8,32,24,240,4,3,16,6048"},
                {"name": "8 304x240", "video_mode": "304,16,56,32,240,8,10,4,6414"},
            ],
        },
        "system_video_mode_menu_pal": {
            "ui": "mister_video_mode",
            "header": "Select PAL CRT Resolution",
            "text": [
                "Try a video mode:",
            ],
            "resolutions": [
                {"name": "1 640x288", "video_mode": "640,32,64,96,288,1,3,17,13100"},
                {"name": "2 640x240", "video_mode": "640,30,60,70,288,6,4,14,12587"},
                {"name": "3 512x288", "video_mode": "512,32,56,72,288,1,3,20,10680"},
                {"name": "4 384x288", "video_mode": "384,16,40,56,288,1,3,17,7850"},
                {"name": "5 352x288", "video_mode": "352,16,40,56,288,1,3,20,7400"},
                {"name": "6 320x288", "video_mode": "320,13,31,52,288,4,3,18,6510"},
            ],
        },
        "system_video_adjust_menu": {
            "ui": "mister_video_adjust",
            "header": "Adjust CRT Screen Position",
            "text": [
                "Press ←↑↓→ to move the image.",
                "ESC to restore.",
            ],
        },
        "rannysnice_wallpapers_menu": {
            "type": "dialog_sub_menu",
            "header": "Ranny Snice Wallpapers Settings",
            "entries": [
                {
                    "title": "# Wallpapers Enabled",
                    "description": "{Ranny-Snice/Ranny-Snice-Wallpapers:yesno}",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id(
                            "Ranny-Snice/Ranny-Snice-Wallpapers", "Ranny Snice Wallpapers"),
                        "ok": [{"type": "rotate_variable", "target": "Ranny-Snice/Ranny-Snice-Wallpapers"}],
                    }
                },
                {
                    "title": "# Aspect Ratio",
                    "description": "{rannysnice_wallpapers_filter}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "rannysnice_wallpapers_filter"}]}
                },
            ]
        },
        "anime0t4ku_wallpapers_menu": {
            "type": "dialog_sub_menu",
            "variables": {
                "anime0t4ku_wallpapers": {"group": "db", "default": "false", "values": ["false", "true"]},
                "pcn_challenge_wallpapers": {"group": "db", "default": "false", "values": ["false", "true"]},
            },
            "header": "Anime0t4ku Wallpapers Settings",
            "entries": [
                {
                    "title": "# Unrestricted Anime0t4ku 16:9 Wallpapers",
                    "description": "{anime0t4ku_wallpapers:enabled}",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id(
                            "anime0t4ku_wallpapers", "Unrestricted Anime0t4ku Wallpapers"),
                        "ok": [{"type": "rotate_variable", "target": "anime0t4ku_wallpapers"}],
                    }
                },
                {
                    "title": "# PCN Challenge 16:9 Wallpapers",
                    "description": "{pcn_challenge_wallpapers:enabled}",
                    "actions": {
                        "uninstall": uninstall_db_action_for_id(
                            "pcn_challenge_wallpapers", "PCN Challenge Wallpapers"),
                        "ok": [{
                            "ui": "confirm",
                            "header": "PCN Challenge Wallpapers",
                            "text": [
                                "Anime0t4ku creates these wallpapers during Pixel Cherry Ninja livestreams.",
                                "They are made live based on suggestions from the chat, often within time limits or specific creative challenges.",
                            ],
                            "actions": [
                                {"title": "Enable", "type": "fixed", "fixed": [{"type": "set_variable", "value": "true", "target": "pcn_challenge_wallpapers"}, {"type": "navigate", "target": "back"}]},
                                {"title": "Disable", "type": "fixed", "fixed": [{"type": "set_variable", "value": "false", "target": "pcn_challenge_wallpapers"}, {"type": "navigate", "target": "back"}]}
                            ],
                        }],
                    }
                },
            ]
        },
        "patrons_menu": {
            "ui": "menu",
            "header": "Patrons Menu",
            "hotkeys": [
                {
                    "keys": [27],
                    "action": [{
                        "type": "condition",
                        "variable": "firmware_needs_reboot",
                        "true": [{
                            "ui": "message",
                            "header": "The Firmware has been changed",
                            "text": ["Please reboot NOW to execute it!"]
                        }],
                        "false": [{"type": "navigate", "target": "back"}]
                    }]
                },
            ],
            "actions": [
                {
                    "title": "Select",
                    "type": "symbol",
                    "symbol": "ok"
                },
                {
                    "title": "Back",
                    "type": "fixed",
                    "fixed": [{
                        "type": "condition",
                        "variable": "firmware_needs_reboot",
                        "true": [{
                            "ui": "message",
                            "header": "The Firmware has been changed",
                            "text": ["Please reboot NOW to execute it!"]
                        }],
                        "false": [{"type": "navigate", "target": "back"}]
                    }]
                }
            ],
            "variables": {
                "ui_theme": {"group": "store", "default": "Blue Installer", "values": ["Blue Installer", "Cyan Night", "Japan", "Aquamarine", "Clean Wall", "Bloody Amber", "Mainframe", "Aurora", "Neon Noir", "Mono"]},
                "firmware_needs_reboot": {"default": "false", "values": ["false", "true"]},
                "timeline_after_logs": {"group": "store", "default": "true", "values": ["true", "false"]},
                "use_settings_screen_theme_in_log_viewer": {"group": "store", "default": "true", "values": ["false", "true"]},
            },
            "entries": [
                {
                    "title": "# Change Theme",
                    "description": "{ui_theme}",
                    "actions": {"ok": [
                        {"type": "rotate_variable", "target": "ui_theme"},
                        {"type": "disable_monochrome_ui"},
                        {"type": "apply_theme"}
                    ]}
                },
                {
                    "title": "# Apply Theme in Log Viewer",
                    "description": "{use_settings_screen_theme_in_log_viewer:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "use_settings_screen_theme_in_log_viewer"}]}
                },
                {
                    "title": "# Timeline in Log Viewer",
                    "description": "{timeline_after_logs:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "timeline_after_logs"}]}
                },
                {
                    "title": "# Advanced Options",
                    "description": "",
                    "actions": {"ok": [{"type": "navigate", "target": "patrons_advanced_menu"}]}
                },
                {
                    "id": "back",
                    "title": "# BACK",
                    "description": "",
                    "actions": {"ok": [
                        {
                            "type": "condition",
                            "variable": "firmware_needs_reboot",
                            "true": [{
                                "ui": "message",
                                "header": "The Firmware has been changed",
                                "text": ["Please reboot NOW to execute it!"]
                            }],
                            "false": [{"type": "navigate", "target": "back"}]
                        },
                    ]}
                },
            ]
        },
        "patrons_advanced_menu": {
            "ui": "menu",
            "header": "Patrons Menu Advanced Options",
            "hotkeys": [
                {
                    "keys": [27],
                    "action": [{
                        "type": "condition",
                        "variable": "firmware_needs_reboot",
                        "true": [{
                            "ui": "message",
                            "header": "The Firmware has been changed",
                            "text": ["Please reboot NOW to execute it!"]
                        }],
                        "false": [{"type": "navigate", "target": "back"}]
                    }]
                },
            ],
            "actions": [
                {
                    "title": "Select",
                    "type": "symbol",
                    "symbol": "ok"
                },
                {
                    "title": "Back",
                    "type": "fixed",
                    "fixed": [{
                        "type": "condition",
                        "variable": "firmware_needs_reboot",
                        "true": [{
                            "ui": "message",
                            "header": "The Firmware has been changed",
                            "text": ["Please reboot NOW to execute it!"]
                        }],
                        "false": [{"type": "navigate", "target": "back"}]
                    }]
                }
            ],
            "formatters": {
                "spinner_option": {"true": "Revert Unstable Spinner Firmware", "false": "Test Experimental Spinner Firmware"},
                "spinner_desc": {"true": "Restore the original MiSTer binary", "false": "For the Taito EGRET II Mini"}
            },
            "variables": {
                "is_test_spinner_firmware_applied": {"default": "false", "values": ["false", "true"]},
                "firmware_needs_reboot": {"default": "false", "values": ["false", "true"]},
            },
            "entries": [
                {
                    "title": "# {is_test_spinner_firmware_applied:spinner_option}",
                    "description": "{is_test_spinner_firmware_applied:spinner_desc}",
                    "actions": {"ok": [
                        {"type": "calculate_is_test_spinner_firmware_applied"},
                        {
                            "type": "condition",
                            "variable": "is_test_spinner_firmware_applied",
                            "true": [{"type": "test_unstable_spinner_firmware"}],
                            "false": [{
                                "ui": "confirm",
                                "header": "WARNING",
                                "alert_level": "red",
                                "preselected_action": "No",
                                "text": [
                                    "This will replace the original firmware with an unstable test version that only works with Arkanoid. All other cores using the mouse WILL work erratically.",
                                    " ",
                                    "You have to revert to the original firmware after you are done testing Arkanoid.",
                                    " ",
                                    "DON'T REPORT ISSUES IN ANY CORE WHILE USING THIS FIRMWARE!"
                                ],
                                "actions": [
                                    {"title": "Yes", "type": "fixed",
                                     "fixed": [{"type": "test_unstable_spinner_firmware"},
                                               {"type": "navigate", "target": "back"}]},
                                    {"title": "No", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]}
                                ],
                            }]
                        }
                    ]}
                },
                {
                    "id": "back",
                    "title": "# BACK",
                    "description": "",
                    "actions": {"ok": [
                        {
                            "type": "condition",
                            "variable": "firmware_needs_reboot",
                            "true": [{
                                "ui": "message",
                                "header": "The Firmware has been changed",
                                "text": ["Please reboot NOW to execute it!"]
                            }],
                            "false": [{"type": "navigate", "target": "back"}]
                        },
                    ]}
                },
            ]
        },
        "arcade_organizer_menu": {
            "type": "dialog_sub_menu",
            "header": "Arcade Organizer Settings",
            "variables": {
                "arcade_organizer_orgdir": {"rename": "orgdir", "group": "ao_ini", "default": "/media/fat/_Arcade/_Organized", "values": ["/media/fat/_Arcade/_Organized", "/media/fat/_Arcade", "/media/fat/_Arcade Organized"]},
                "arcade_organizer_topdir": {"rename": "topdir", "group": "ao_ini", "default": "", "values": ["", "platform", "core", "year"]},
                "arcade_organizer_skipalts": {"rename": "skipalts", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
            },
            "formatters": {
                'orgdir_description': {
                    "/media/fat/_Arcade/_Organized": "On 'Organized' folder under 'Arcade'",
                    "/media/fat/_Arcade": "Directly on 'Arcade' folder",
                    "/media/fat/_Arcade Organized": "On new folder 'Arcade Organized'",
                },
                'capitalize': {"": "", "platform": "Platform", "core": "Core", "year": "Year"},
            },
            "entries": [
                {
                    "title": "# Arcade Organizer Enabled",
                    "description": "{arcade_organizer:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer"}]}
                },
                {
                    "title": "# Arcade Organizer Folders",
                    "description": "{arcade_organizer_orgdir:orgdir_description}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_orgdir"}]}
                },
                {
                    "title": "# Top additional folders",
                    "description": "{arcade_organizer_topdir:capitalize}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_topdir"}]}
                },
                {
                    "title": "# Skip MRA-Alternatives",
                    "description": "{arcade_organizer_skipalts:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_skipalts"}]}
                },
                {
                    "title": "# Alphabetic",
                    "description": "Options for 0-9 and A-Z folders",
                    "actions": {"ok": [{"type": "navigate", "target": "arcade_organizer_alphabetic_menu"}]}
                },
                {
                    "title": "# Region",
                    "description": "Options for Regions (World, Japan, USA...)",
                    "actions": {"ok": [{"type": "navigate", "target": "arcade_organizer_region_menu"}]}
                },
                {
                    "title": "# Collections",
                    "description": "Options for Platform, Core, Category, Year...",
                    "actions": {"ok": [{"type": "navigate", "target": "arcade_organizer_collections_menu"}]}
                },
                {
                    "title": "# Video & Input",
                    "description": "Options for Rotation, Resolution, Inputs...",
                    "actions": {"ok": [{"type": "navigate", "target": "arcade_organizer_video_input_menu"}]}
                },
                {
                    "title": "# Extra Software",
                    "description": "Options for Homebrew, Bootleg, Hacks...",
                    "actions": {"ok": [{"type": "navigate", "target": "arcade_organizer_extra_software_menu"}]}
                },
                {
                    "title": "# Advanced Submenu",
                    "description": "Advanced Options",
                    "actions": {"ok": [{"type": "navigate", "target": "arcade_organizer_advanced_menu"}]}
                },
            ]
        },
        "arcade_organizer_alphabetic_menu": {
            "type": "dialog_sub_menu",
            "header": "Arcade Organizer Alphabetic Options",
            "variables": {
                "arcade_organizer_az_dir": {"rename": "az_dir", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
            },
            "entries": [
                {
                    "title": "# Alphabetic folders",
                    "description": "{arcade_organizer_az_dir:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_az_dir"}]}
                },
            ]
        },
        "arcade_organizer_region_menu": {
            "type": "dialog_sub_menu",
            "header": "Arcade Organizer Region Options",
            "variables": {
                "arcade_organizer_region_dir": {"rename": "region_dir", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_region_main": {"rename": "region_main", "group": "ao_ini", "default": "DEV PREFERRED", "values": ["DEV PREFERRED", "Japan", "World", "USA", "Asia", "Europe", "Hispanic", "Spain", "Argentina", "Italy", "Brazil", "France", "Germany"]},
                "arcade_organizer_region_others": {"rename": "region_others", "group": "ao_ini", "default": "1", "values": ["1", "0", "2"]},
            },
            "formatters": {
                "arcade_organizer_region_main_formatter": {"DEV PREFERRED": "Region chosen by the MRA maintainer"}
            },
            "entries": [
                {
                    "title": "# Region folders",
                    "description": "{arcade_organizer_region_dir:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_region_dir"}]}
                },
                {
                    "title": "# Main region",
                    "description": "{arcade_organizer_region_main:arcade_organizer_region_main_formatter}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_region_main"}]}
                },
                {
                    "title": "# MRAs with other regions",
                    "description": "{arcade_organizer_region_others:bool_flag_presence_text=Region}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_region_others"}]}
                },
            ]
        },
        "arcade_organizer_collections_menu": {
            "type": "dialog_sub_menu",
            "header": "Arcade Organizer Collections Options",
            "variables": {
                "arcade_organizer_platform_dir": {"rename": "platform_dir", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_core_dir": {"rename": "core_dir", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_category_dir": {"rename": "category_dir", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_manufacturer_dir": {"rename": "manufacturer_dir", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_series_dir": {"rename": "series_dir", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_best_of_dir": {"rename": "best_of_dir", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
            },
            "entries": [
                {
                    "title": "# Platform folders",
                    "description": "{arcade_organizer_platform_dir:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_platform_dir"}]}
                },
                {
                    "title": "# MiSTer Core folders",
                    "description": "{arcade_organizer_core_dir:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_core_dir"}]}
                },
                {
                    "title": "# Year options",
                    "description": "",
                    "actions": {"ok": [{"type": "navigate", "target": "arcade_organizer_year_options_menu"}]}
                },
                {
                    "title": "# Category folders",
                    "description": "{arcade_organizer_category_dir:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_category_dir"}]}
                },
                {
                    "title": "# Manufacturer folders",
                    "description": "{arcade_organizer_manufacturer_dir:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_manufacturer_dir"}]}
                },
                {
                    "title": "# Series folders",
                    "description": "{arcade_organizer_series_dir:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_series_dir"}]}
                },
                {
                    "title": "# Best-of folders",
                    "description": "{arcade_organizer_best_of_dir:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_best_of_dir"}]}
                },
            ]
        },
        "arcade_organizer_year_options_menu": {
            "type": "dialog_sub_menu",
            "header": "Arcade Organizer Year Options",
            "variables": {
                "arcade_organizer_year_dir": {"rename": "year_dir", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_decades_dir": {"rename": "decades_dir", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
            },
            "entries": [
                {
                    "title": "# Year folders",
                    "description": "{arcade_organizer_year_dir:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_year_dir"}]}
                },
                {
                    "title": "# Decade folders",
                    "description": "{arcade_organizer_decades_dir:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_decades_dir"}]}
                },
            ]
        },
        "arcade_organizer_video_input_menu": {
            "type": "dialog_sub_menu",
            "header": "Arcade Organizer Video & Inputs Options",
            "variables": {
                "arcade_organizer_move_inputs": {"rename": "move_inputs", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_num_buttons": {"rename": "num_buttons", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_special_controls": {"rename": "special_controls", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_num_controllers": {"rename": "num_controllers", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_cocktail_dir": {"rename": "cocktail_dir", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_num_monitors": {"rename": "num_monitors", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
            },
            "entries": [
                {
                    "title": "# Resolution options",
                    "description": "",
                    "actions": {"ok": [{"type": "navigate", "target": "arcade_organizer_resolution_menu"}]}
                },
                {
                    "title": "# Rotation options",
                    "description": "",
                    "actions": {"ok": [{"type": "navigate", "target": "arcade_organizer_rotation_menu"}]}
                },
                {
                    "title": "# Move Inputs folders",
                    "description": "{arcade_organizer_move_inputs:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_move_inputs"}]}
                },
                {
                    "title": "# Num Buttons folders",
                    "description": "{arcade_organizer_num_buttons:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_num_buttons"}]}
                },
                {
                    "title": "# Special Inputs folders",
                    "description": "{arcade_organizer_special_controls:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_special_controls"}]}
                },
                {
                    "title": "# Num Controllers folders",
                    "description": "{arcade_organizer_num_controllers:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_num_controllers"}]}
                },
                {
                    "title": "# Cocktail folders",
                    "description": "{arcade_organizer_cocktail_dir:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_cocktail_dir"}]}
                },
                {
                    "title": "# Num Monitors folders",
                    "description": "{arcade_organizer_num_monitors:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_num_monitors"}]}
                },
            ]
        },
        "arcade_organizer_resolution_menu": {
            "type": "dialog_sub_menu",
            "header": "Arcade Organizer Resolution Options",
            "variables": {
                "arcade_organizer_resolution_dir": {"rename": "resolution_dir", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_resolution_15khz": {"rename": "resolution_15khz", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_resolution_24khz": {"rename": "resolution_24khz", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_resolution_31khz": {"rename": "resolution_31khz", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
            },
            "entries": [
                {
                    "title": "# Resolution folders",
                    "description": "{arcade_organizer_resolution_dir:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_resolution_dir"}]}
                },
                {
                    "title": "# 15 kHz Scan Rate",
                    "description": "{arcade_organizer_resolution_15khz:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_resolution_15khz"}]}
                },
                {
                    "title": "# 24 kHz Scan Rate",
                    "description": "{arcade_organizer_resolution_24khz:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_resolution_24khz"}]}
                },
                {
                    "title": "# 31 kHz Scan Rate",
                    "description": "{arcade_organizer_resolution_31khz:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_resolution_31khz"}]}
                },
            ]
        },
        "arcade_organizer_rotation_menu": {
            "type": "dialog_sub_menu",
            "header": "Arcade Organizer Rotation Options",
            "variables": {
                "arcade_organizer_rotation_dir": {"rename": "rotation_dir", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_rotation_0": {"rename": "rotation_0", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_rotation_90": {"rename": "rotation_90", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_rotation_270": {"rename": "rotation_270", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_rotation_180": {"rename": "rotation_180", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
                "arcade_organizer_flip": {"rename": "flip", "group": "ao_ini", "default": "true", "values": ["false", "true"]},
            },
            "entries": [
                {
                    "title": "# Rotation folders",
                    "description": "{arcade_organizer_rotation_dir:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_rotation_dir"}]}
                },
                {
                    "title": "# Horizontal",
                    "description": "{arcade_organizer_rotation_0:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_rotation_0"}]}
                },
                {
                    "title": "# Vertical Clockwise",
                    "description": "{arcade_organizer_rotation_90:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_rotation_90"}]}
                },
                {
                    "title": "# Vertical Counter-Clockwise",
                    "description": "{arcade_organizer_rotation_270:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_rotation_270"}]}
                },
                {
                    "title": "# Horizontal (reversed)",
                    "description": "{arcade_organizer_rotation_180:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_rotation_180"}]}
                },
                {
                    "title": "# Cores with Flip in opposite Rotations",
                    "description": "{arcade_organizer_flip:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_flip"}]}
                },
            ]
        },
        "arcade_organizer_extra_software_menu": {
            "type": "dialog_sub_menu",
            "header": "Arcade Organizer Extra Software Options",
            "variables": {
                "arcade_organizer_homebrew": {"rename": "homebrew", "group": "ao_ini", "default": "1", "values": ["1", "0", "2"]},
                "arcade_organizer_bootleg": {"rename": "bootleg", "group": "ao_ini", "default": "1", "values": ["1", "0", "2"]},
                "arcade_organizer_enhancements": {"rename": "enhancements", "group": "ao_ini", "default": "1", "values": ["1", "0", "2"]},
                "arcade_organizer_translations": {"rename": "translations", "group": "ao_ini", "default": "1", "values": ["1", "0", "2"]},
            },
            "entries": [
                {
                    "title": "# Homebrew",
                    "description": "{arcade_organizer_homebrew:bool_flag_presence_text=Homebrew}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_homebrew"}]}
                },
                {
                    "title": "# Bootleg",
                    "description": "{arcade_organizer_bootleg:bool_flag_presence_text=Bootleg}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_bootleg"}]}
                },
                {
                    "title": "# Enhancements",
                    "description": "{arcade_organizer_enhancements:bool_flag_presence_text=Enhancements}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_enhancements"}]}
                },
                {
                    "title": "# Translations",
                    "description": "{arcade_organizer_translations:bool_flag_presence_text=Translations}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_translations"}]}
                },
            ]
        },
        "arcade_organizer_advanced_menu": {
            "type": "dialog_sub_menu",
            "header": "Arcade Organizer Advanced Options",
            "variables": {
                "arcade_organizer_prepend_year": {"rename": "prepend_year", "group": "ao_ini", "default": "false", "values": ["false", "true"]},
                "arcade_organizer_verbose": {"rename": "verbose", "group": "ao_ini", "default": "false", "values": ["false", "true"]},
                "arcade_organizer_folders_list": {"default": ""}
            },
            "entries": [
                {
                    "title": "# Chronological sort below",
                    "description": "{arcade_organizer_prepend_year:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_prepend_year"}]}
                },
                {
                    "title": "# Verbose script output",
                    "description": "{arcade_organizer_verbose:yesno}",
                    "actions": {"ok": [{"type": "rotate_variable", "target": "arcade_organizer_verbose"}]}
                },
                {
                    "title": "# Clean Folders",
                    "description": "Deletes the Arcade Organizer folders",
                    "actions": {"ok": [
                        {"type": "calculate_arcade_organizer_folders"},
                        {
                            "type": "condition",
                            "variable": "has_arcade_organizer_folders",
                            "true": [
                                {
                                    "ui": "confirm",
                                    "header": "ARE YOU SURE?",
                                    "text": [
                                        "WARNING! You will lose ALL the data contained in the folders:",
                                        "{arcade_organizer_folders_list}"
                                    ],
                                    "alert_level": "black",
                                    "preselected_action": "No",
                                    "actions": [
                                        {"title": "Yes", "type": "fixed", "fixed": [
                                            {"type": "clean_arcade_organizer_folders"},
                                            {"ui": "message", "text": ["Organized folder Cleared"]}
                                        ]},
                                        {"title": "No", "type": "fixed", "fixed": [{"ui": "message", "text": ["Operation Canceled"]}]}
                                    ],
                                }
                            ],
                            "false": [{"ui": "message", "text": ["Operation Canceled"]}]
                        },
                    ]}
                },
            ]
        },
    }
}
    return model


def _retroaccount_account_entry(): return {
    "id": "account",
    "title": "# Account",
    "description": "From RetroAccount. {retroaccount_checking}",
    "actions": {
        "ok": [{"type": "navigate", "target": "retroaccount_account_menu"}],
    }
}


def _retroaccount_login_entry(): return {
    "id": "login",
    "title": "# Login",
    "description": "Login to RetroAccount",
    "actions": {"ok": [{
        "ui": "device_login",
        "header": "Device Login",
        "success_effects": [
            {"type": "set_variable", "target": "retroaccount_open_account_after_login", "value": "true"},
            {"type": "apply_theme"},
            {"type": "navigate", "target": "main_menu_account"},
        ],
        "failure_effects": [{"type": "navigate", "target": "back"}],
    }]}
}

def _main_menu(retroaccount_logged_in): return {
    "ui": "menu",
    "header": "Update All {update_all_version} Settings",
    "variables": {
        "retroaccount_checking": {"default": ""},
        "retroaccount_open_account_after_login": {"default": "false", "values": ["false", "true"]},
    },
    "hotkeys": [{"keys": [27], "action": _try_abort()}],
    "actions": [
        {"title": "Select", "type": "symbol", "symbol": "ok"},
        {"title": "Toggle",  "type": "symbol", "symbol": "toggle"},
        {"title": "Abort", "type": "fixed", "fixed": _try_abort()}
    ],
    "entries": [
        {
            "title": "# Main Distribution",
            "description": "{main_updater:enabled} Main cores from {encc_forks}",
            "actions": {
                "ok": [{"type": "navigate", "target": "main_distribution_menu"}],
                "toggle": [{"type": "rotate_variable", "target": "main_updater"}],
            }
        },
        {
            "title": "# JTCORES for MiSTer",
            "description": "{jotego_updater:enabled} Cores by Jotego Team ({download_beta_cores})",
            "actions": {
                "ok": [{"type": "navigate", "target": "jtcores_menu"}],
                "toggle": [{"type": "rotate_variable", "target": "jotego_updater"}],
            }
        },
        {},  # separator
        {
            "title": "# Other Cores",
            "description": "Coin-Op Collection, LLAPI, Y/C, more...",
            "actions": {
                "ok": [{"type": "navigate", "target": "other_cores_menu"}],
            }
        },
        {
            "id": "frontends",
            "title": "# Frontends",
            "description": "Turn the MiSTer menu into a console UI",
            "actions": {"ok": [{"type": "navigate", "target": "frontends_menu"}]}
        },
        {
            "title": "# Tools & Scripts",
            "description": "Zaparoo, Names TXT, Pocket, Scripts...",
            "actions": {
                "ok": [{"type": "navigate", "target": "tools_and_scripts_menu"}],
            }
        },
        {
            "title": "# Extra Content",
            "description": "ROMs, BIOS & Wallpapers",
            "actions": {
                "ok": [{"type": "navigate", "target": "extra_content_menu"}],
            }
        },
        {},  # separator
        _retroaccount_account_entry() if retroaccount_logged_in else _retroaccount_login_entry(),
        {
            "id": "patrons_menu",
            "title": "# Patrons Menu",
            "description": "Timeline, Themes, etc... 2026.02.13",
            "actions": {"ok": [
                {"type": "calculate_has_right_available_code"},
                {
                    "type": "condition",
                    "variable": "has_right_available_code",
                    "true": [{"type": "navigate", "target": "patrons_menu"}],
                    "false": [{
                        "ui": "message",
                        "header": "Patrons Menu locked",
                        "text": [
                            "Requires the @Update All Extras@ patron benefit.",
                            " ",
                            "Support ~patreon.com/theypsilon~ and then sign in from the @Login@ menu to unlock it.",
                            " ",
                            "Thank you for your support!",
                        ],
                        "effects": [{
                            "ui": "message",
                            "header": "Support MiSTer",
                            "text": [
                                "Consider supporting @Alexey Melnikov@ aka @'Sorgelig'@ for his invaluable work as the main maintainer of the MiSTer Project: ~patreon.com/FPGAMiSTer~",
                                " ",
                                "Other key contributors:",
                                " ·@Ace@ ~ko-fi.com/ace9921~ - Arcade cores",
                                " ·@Artemio@ ~patreon.com/aurbina~ - Testing tools",
                                " ·@Coin-Op@ ~patreon.com/atrac17~ - Arcade cores",
                                " ·@furrtek@ ~patreon.com/furrtek~ - Reverse engineering hardware",
                                " ·@JimmyStones@ ~ko-fi.com/jimmystones~ - Arcade cores",
                                " ·@JOTEGO@ ~patreon.com/jotego~ - Arcade & Console cores",
                                " ·@1FPGA@ ~patreon.com/1fpga~ - Firmware rewrite",
                                " ·@Pierco@ ~ko-fi.com/pierco~ - Arcade cores",
                                " ·@Srg320@ ~patreon.com/srg320~ - Console cores",
                                " ·@theypsilon@ ~patreon.com/theypsilon~ - Updaters & Other Tools",
                                " ·@wizzo@ ~patreon.com/wizzo~ - Tools & scripts",
                                " ",
                                "Your favorite open-source projects require your support to keep evolving!"
                            ]
                        }],
                    }]
                }
            ]}
        },
        {
            "id": "system_options",
            "title": "# System Options",
            "description": "",
            "actions": {"ok": [{"type": "navigate", "target": "system_options_menu"}]}
        },
        {},  # separator
        {
            "title": "SAVE",
            "description": "Writes all changes to the INI file/s",
            "actions": {"ok": [
                {"type": "calculate_needs_save"},
                {
                    "type": "condition",
                    "variable": "needs_save",
                    "true": [{
                        "ui": "confirm",
                        "header": "Are you sure?",
                        "text": [
                            "Following files will be overwritten with your changes:",
                            "{needs_save_file_list}"
                        ],
                        "preselected_action": "No",
                        "actions": [
                            {
                                "title": "Yes",
                                "type": "fixed",
                                "fixed": [{"type": "save"}, {"type": "navigate", "target": "back"}]
                            },
                            {
                                "title": "No",
                                "type": "fixed",
                                "fixed": [{"type": "navigate", "target": "back"}]
                            }
                        ],
                    }],
                    "false": [{"ui": "message", "text": ["No changes to save"]}]
                }
            ]}
        },
        {
            "id": "exit_and_run",
            "title": "EXIT and RUN UPDATE ALL",
            "description": "",
            "actions": {"ok": [
                {"type": "calculate_needs_save"},
                {
                    "type": "condition",
                    "variable": "needs_save",
                    "true": [{
                        "ui": "menu",
                        "header": "Unsaved Changes",
                        "text": [
                            "There are changes you can save before running.",
                            "Choose how to continue:",
                        ],
                        "hotkeys": [
                            {"keys": [27], "action": [{"type": "navigate", "target": "back"}]},
                        ],
                        "entries": [
                            {
                                "title": "SAVE AND RUN",
                                "description": "Keep changes for future runs",
                                "actions": {"ok": [
                                    {"type": "save"},
                                    {"type": "navigate", "target": "exit_and_run"},
                                ]},
                            },
                            {
                                "title": "IGNORE CHANGES AND RUN",
                                "description": "Use the previously saved settings",
                                "actions": {"ok": [
                                    {"type": "prepare_exit_without_save"},
                                    {"type": "navigate", "target": "exit_and_run"},
                                ]},
                            },
                        ],
                        "actions": [
                            {"title": "Select", "type": "symbol", "symbol": "ok"},
                            {"title": "Back", "type": "fixed", "fixed": [
                                {"type": "navigate", "target": "back"},
                            ]},
                        ],
                    }],
                    "false": [{"type": "navigate", "target": "exit_and_run"}]
                }
            ]}
        }
    ],
    "on_idle": [
        {"type": "retroaccount_check_state"},
        {
            "type": "condition",
            "variable": "retroaccount_open_account_after_login",
            "true": [
                {"type": "set_variable", "target": "retroaccount_open_account_after_login", "value": "false"},
                {"type": "navigate", "target": "retroaccount_account_menu"},
            ],
            "false": [],
        },
    ]
}


def _try_access_patrons_menu(): return [
    {"type": "calculate_has_right_available_code"},
    {
        "type": "condition",
        "variable": "has_right_available_code",
        "true": [{"type": "navigate", "target": "patrons_menu"}],
        "false": [{
            "ui": "message",
            "header": "Update All Extras not enabled!",
            "text": [
                "This menu contains exclusive content for patrons only.",
                " ",
                "Support ~patreon.com/theypsilon~ and then log in via the @Login@ menu entry to unlock premium options.",
                " ",
                "Thank you so much for your support!",
            ],
            "effects": [{
                "ui": "message",
                "header": "Support MiSTer",
                "text": [
                    "Consider supporting @Alexey Melnikov@ aka @'Sorgelig'@ for his invaluable work as the main maintainer of the MiSTer Project: ~patreon.com/FPGAMiSTer~",
                    " ",
                    "Other key contributors:",
                    " ·@Ace@ ~ko-fi.com/ace9921~ - Arcade cores",
                    " ·@Artemio@ ~patreon.com/aurbina~ - Testing tools",
                    " ·@atrac17@ ~patreon.com/atrac17~ - MRAs & Modelines",
                    " ·@Blackwine@ ~patreon.com/blackwine~ - Arcade cores",
                    " ·@FPGAZumSpass@ ~patreon.com/FPGAZumSpass~ - Console & Computer cores",
                    " ·@d0pefish@ ~ko-fi.com/d0pefish~ - mt32pi author",
                    " ·@JOTEGO@ ~patreon.com/jotego~ - Arcade & Console cores",
                    " ·@MiSTer-X@ ~patreon.com/MrX_8B~ - Arcade cores",
                    " ·@Nullobject@ ~patreon.com/nullobject~ - Arcade cores",
                    " ·@Srg320@ ~patreon.com/srg320~ - Console cores",
                    " ·@theypsilon@ ~patreon.com/theypsilon~ - Downloader, Update All & Other Tools",
                    " ",
                    "Your favorite open-source projects require your support to keep evolving!"
                ]
            }],
        }]
    }
]


def _try_abort(): return [
    {"type": "calculate_needs_save"},
    {
        "type": "condition",
        "variable": "needs_save",
        "true": [{
            "ui": "confirm",
            "header": "INI file/s were not saved",
            "text": ["Do you really want to abort Update All without saving your changes?"],
            "actions": [
                {"title": "Yes", "type": "fixed", "fixed": [{"type": "prepare_exit_without_save"}, {"type": "navigate", "target": "abort"}]},
                {"title": "No", "type": "fixed", "fixed": [{"type": "navigate", "target": "back"}]}
            ],
        }],
        "false": [{"ui": "message", "text": ["Pressed ESC/Abort", "Closing Update All..."], "hotkeys": [{"keys": [27], "action": [{"type": "prepare_exit_without_save"}, {"type": "navigate", "target": "abort"}]}], "effects": [{"type": "prepare_exit_without_save"}, {"type": "navigate", "target": "abort"}]}]
    }
]


def _try_toggle_update_names_txt(): return [
    {
        "type": "condition",
        "variable": "names_txt_updater",
        "true": [{"type": "rotate_variable", "target": "names_txt_updater"}],
        "false": [
            {"type": "calculate_names_txt_file_warning"},
            {
                "type": "condition",
                "variable": "names_txt_file_warning",
                "true": [{
                    "ui": "message",
                    "text": ["WARNING! Your current names.txt file will be overwritten after updating"],
                    "alert_level": "black",
                    "effects": [{"type": "rotate_variable", "target": "names_txt_updater"}, {"type": "navigate", "target": "back"}],
                }],
                "false": [{"type": "rotate_variable", "target": "names_txt_updater"}]
            }
        ]
    }
]


def _roms_copyright_notice(variable): return {
    "type": "condition",
    "variable": variable,
    "false": [{
        "ui": "confirm",
        "header": "COPYRIGHT NOTICE",
        "text": [
            "This database may contain links to copyrighted ROMs, potentially",
            "illegal in your region. Activating this option signifies your",
            "responsibility for any processing and downloading of files within.",
            " ",
            "The author and contributors of this script disclaim all liability",
            "for any legal infringements arising from the use of these links.",
            " ",
            "Users must ensure compliance with local laws and regulations.",
            " ",
            " ",
            "Do you accept these terms and take full responsibility for legal",
            "compliance in your use of this software?"
        ],
        "alert_level": "black",
        "preselected_action": "No",
        "actions": [
            {"title": "Yes", "type": "fixed", "fixed": [{"type": "rotate_variable", "target": variable}, {"type": "navigate", "target": "back"}]},
            {"title": "No", "type": "fixed", "fixed": [{"ui": "message", "text": ["Operation Canceled"]}]}
        ],
    }],
    "true": [{"type": "rotate_variable", "target": variable}]
}
