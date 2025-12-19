flowchart TD
    A["STATE_BBT_APPROVED DONE"] -->|Request Stop by C2/C3/C4| B["STATE_DELETION_REQUEST_NS"]
    B -->|Approve by C3| C["STATE_DELETION_REQUEST_BBT"]
    B -->|Reject by C3| A
    C -->|Approve by C4| D["STATE_STOPPED"]
    C -->|Reject by C4| A

