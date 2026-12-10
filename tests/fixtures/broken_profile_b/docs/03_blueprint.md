# Blueprint — Broken Profile B Fixture
Ref: `F-01`, `BR-01`
Declared snippet: `snippets/acme-price-format.liquid`

```sql
CREATE TABLE orders (
  id UUID PRIMARY KEY,
  total_cents BIGINT NOT NULL
);
```

```js
window.AcmeCart = {
  async addItems(items) { return items; },
  async get() { return {}; }
};
```
