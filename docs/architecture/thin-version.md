# Thin version: design of milestone 1

Serves `specs/001-thin-version/spec.md`. It is the first working slice of [the full design](system-design.md).

## The parts
```mermaid
flowchart LR
    you(["You"]) -->|"break the shop"| flag[("Switch file<br/>new_checkout on or off")]
    load["Test customers<br/>keep ordering"] --> orders["Orders service"]
    orders -->|"reads on every order"| flag
    prom["Prometheus"] -->|"collects numbers"| orders
    prom -->|"too many failures"| am["Alertmanager"]
    am -->|"alert with secret"| api
    subgraph agent["Agent"]
        api["Receiver"]
        db[("Database<br/>incidents, jobs,<br/>actions, timeline")]
        worker["Worker"]
    end
    api -->|"incident and job,<br/>saved together"| db
    worker <-->|"takes a job,<br/>saves each step"| db
    worker -->|"turns the switch off"| flag
    worker -->|"do orders work again?"| prom
```

## One incident
```mermaid
sequenceDiagram
    actor You
    participant S as Shop
    participant P as Prometheus and Alertmanager
    participant R as Receiver
    participant D as Database
    participant W as Worker
    You->>S: turn new_checkout on
    S-->>P: orders fail
    P->>R: alert, with the secret
    R->>D: save incident and job together
    R-->>P: received
    P->>R: the same alert again
    R->>D: note the repeat, no new job
    W->>D: take the job
    W->>D: save the action and its undo
    W->>S: turn new_checkout off
    W->>D: plan the check for 5 minutes later
    W->>P: how many orders fail now?
    alt orders work again
        W->>D: mitigated
    else still failing, or no numbers
        W->>S: undo: turn new_checkout on
        W->>D: needs a person
    end
```

## Why a crash does not repeat the action
"Turn the switch off" gives the same result once or twice, so doing it again after a crash is harmless. The database also
allows one action per incident. The undo is saved first, so a crash can never leave a change that nobody can take back.
