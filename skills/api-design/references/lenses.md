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

## 2. Declarative replace

```ts
// Before: a retry inserts twice; a crash between the calls leaves half a change
await layout.insert(dashboard, 1, chart)
await layout.remove(dashboard, 3)

// After, single owner: set the whole value
await layout.set(dashboard, [header, chart, table])

// After, concurrent writers: a whole-value set would erase another writer, so send an event deduplicated by id
await spend.record({ id: chargeId, account, cents: 500 })
```

## 3. Orthogonality

```ts
// Before: a sibling per combination, then a boolean tail for the rest
exportUsersCsv(); exportUsersJson(); exportOrdersCsv()
exportData("orders", true, false)

// After: one named argument per axis
exportData({ table: "orders", format: "csv", gzip: true })
```

## 4. Encapsulation

```ts
// Before: every caller knows the store, the key layout, the encoding and the TTL
await redis.set(`session:${user.id}`, JSON.stringify(session), "EX", 3600)

// After: all four can change inside one module
await sessions.save(user.id, session)

// Fake seam: hides nothing, so delete it and call the client
const getUser = (id: string) => userClient.getUser(id)
```
