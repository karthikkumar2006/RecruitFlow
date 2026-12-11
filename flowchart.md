flowchart TD
    A([START]) --> B[Launch Application]
    B --> C[Collect Job Posts]
    C --> D[Validate Job Information]
    D --> E{Valid Job?}

    E -- No --> F[Reject Job]
    F --> C

    E -- Yes --> G[Filter by Role and Location]
    G --> H{Matches Requirements?}

    H -- No --> I[Discard Job]
    H -- Yes --> J[Extract Recruiter Details]

    J --> K[(Store in SQLite Database)]
    K --> L[Analyze Candidate Resume]
    L --> M[Generate Resume Draft]
    M --> N[Prepare Personalized Email]

    N --> O{Human Approval?}
    O -- No --> P[Edit Email Draft]
    P --> N

    O -- Yes --> Q[Send Approved Email]
    Q --> R[Track Replies]
    R --> S[Update Database]
    S --> T[Display Analytics Dashboard]
    T --> U([END])
