flowchart TD
    A["STATE_BBT_APPROVED DONE"] -->|Re-update by any role| B["STATE_NEW (Clone Record)"]
    B -->|Start approval workflow| C["STATE_TRUONG_PHONG_APPROVED"]
    C --> D["STATE_LE_APPROVED"]
    D --> E["STATE_BBT_APPROVED DONE"]
