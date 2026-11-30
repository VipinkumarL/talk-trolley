# Testing Checklist

## Automated backend tests

```powershell
docker compose run --rm backend pytest -q
```

Coverage includes health, multilingual parsing, number/unit normalization, whole-basket quote shape, and add → compare → choose → confirm API flow.

## Manual app checks

- [ ] App loads at `http://localhost:3000`.
- [ ] Backend connected status appears.
- [ ] Typed sample request creates four list item types.
- [ ] Quantity update modifies milk quantity rather than adding another card.
- [ ] Remove action removes bread.
- [ ] Compare shows two platform cards and fee breakdowns.
- [ ] Both results visibly state simulated/demo data.
- [ ] Choosing a platform asks for explicit approval.
- [ ] Approval opens the handoff sheet and says no order/payment occurred.
- [ ] Typed input still works when speech recognition is unsupported or microphone permission is denied.
