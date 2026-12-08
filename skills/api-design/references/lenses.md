# Lens examples

Each example is TypeScript; the lens holds in any language.

## 1. Single source of truth

```ts
// Before: total is a second copy of items, free to disagree
type Cart = { items: Item[]; total: number }

// After: derived on demand; the receipt freezes what was actually charged
type Cart = { items: Item[] }
const total = (cart: Cart) => cart.items.reduce((sum, i) => sum + i.price * i.qty, 0)
type Receipt = { items: Item[]; paid: number }
```

## 2. Functional core, imperative shell

```ts
// Before: the rule can't run without a database, a clock and a mailer
async function remind(id: string) {
  const inv = await db.invoices.get(id)
  if (inv.paid || Date.now() < inv.dueAt) return
  await mailer.send(inv.email, Date.now() < inv.dueAt + 7 * DAY ? "nudge" : "final")
}

// After: the core decides, the shell fetches and acts
const reminder = (inv: Invoice, now: number): "none" | "nudge" | "final" =>
  inv.paid || now < inv.dueAt ? "none" : now < inv.dueAt + 7 * DAY ? "nudge" : "final"

async function remind(id: string) {
  const inv = await db.invoices.get(id)
  const kind = reminder(inv, Date.now())
  if (kind !== "none") await mailer.send(inv.email, kind)
}
```

Property tests, state-machine tests, simulations, and shadow runs of `reminder` now cost almost nothing.

## 3. Illegal states unrepresentable

```ts
// Before: 8 combinations, 3 legal; every function taking an email re-checks it
type Signup = { loading: boolean; user?: User; error?: string }
declare function invite(email: string): void

// After: only the legal states exist; holding an Email proves it parsed
type Signup = { state: "loading" } | { state: "done"; user: User } | { state: "failed"; error: string }
type Email = string & { readonly __brand: "Email" }
declare function parseEmail(raw: string): Email | undefined // the one check, at the boundary
declare function invite(email: Email): void
```

## 4. Declarative replace

```ts
// Before: a retry inserts twice; a crash between the calls leaves half a change
await layout.insert(dashboard, 1, chart)
await layout.remove(dashboard, 3)

// After, single owner: set the whole value
await layout.set(dashboard, [header, chart, table])

// After, concurrent writers: a whole-value set would erase another writer, so send an event deduplicated by id
await spend.record({ id: chargeId, account, cents: 500 })
```

## 5. Orthogonality

```ts
// Before: a sibling per combination, then a boolean tail for the rest
exportUsersCsv(); exportUsersJson(); exportOrdersCsv()
exportData("orders", true, false)

// After: one named argument per axis
exportData({ table: "orders", format: "csv", gzip: true })
```

## 6. Encapsulation

```ts
// Before: every caller knows the store, the key layout, the encoding and the TTL
await redis.set(`session:${user.id}`, JSON.stringify(session), "EX", 3600)

// After: all four can change inside one module
await sessions.save(user.id, session)

// Fake seam: hides nothing, so delete it and call the client
const getUser = (id: string) => userClient.getUser(id)
```
