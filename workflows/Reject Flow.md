flowchart TD
    A["Any role"] -->|Reject| B["STATE_REJECTED"]
    B -->|Update/Resubmit| C["STATE_NEW"]
