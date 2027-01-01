# V455 — Vehicle dimension evidence contract

V451 needs four per-car dimensions to locate the four wheel centres: vehicle
length, vehicle width, wheelbase and axle track width. V228 currently leaves
physical values blank. V455 adds a separate intake contract so those missing
inputs can be gathered without manufacturing numbers.

## Acceptance boundary

- Each of the four dimensions is positive, finite and expressed in metres.
- Each field has its own source name, URL, source date, checked date, unit,
  explicit car/team scope and reviewer.
- Evidence for another car is rejected.
- Structurally complete evidence remains `SOURCE_REVIEW_REQUIRED`; it is not
  automatically promoted to runtime.
- The blank 18-car intake contains null dimensions and null evidence only.

## Integration status

V455 is an intake and validation layer only. It does not change V228, create
vehicle dimensions, couple V161 motion to V101, or activate the two-wheels-out
rule in the live race. V451 still requires approved dimensions and synchronized
time-step poses from the actual race runtime.
