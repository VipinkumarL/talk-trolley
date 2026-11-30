import { Minus, Plus, ShoppingCart, Trash2 } from "lucide-react";

const LABELS = {
  milk: "Milk", curd: "Curd", paneer: "Paneer", butter: "Butter", cheese: "Cheese", bread: "Bread", eggs: "Eggs",
  rice: "Rice", atta: "Wheat flour", sugar: "Sugar", salt: "Salt", oil: "Cooking oil", tea: "Tea", coffee: "Coffee",
  tomato: "Tomato", onion: "Onion", potato: "Potato", carrot: "Carrot", cucumber: "Cucumber", capsicum: "Capsicum",
  banana: "Banana", apple: "Apple", orange: "Orange", grapes: "Grapes", lemon: "Lemon", chilli: "Green chilli",
  ginger: "Ginger", garlic: "Garlic", dal: "Toor dal", oats: "Oats",
};

export default function ListPanel({ items, onChangeQuantity, onRemove, onCompare, busy }) {
  return (
    <section className="panel list-panel">
      <div className="panel-heading">
        <div><span className="eyebrow">YOUR BASKET</span><h2><ShoppingCart size={19} /> Grocery list <span className="count-bubble">{items.length}</span></h2></div>
        <button className="text-button" onClick={onCompare} disabled={!items.length || busy}>Compare basket <span>→</span></button>
      </div>
      {items.length === 0 ? (
        <div className="empty-list"><ShoppingCart size={27} /><strong>Your list is empty</strong><span>Talk or type to add groceries.</span></div>
      ) : (
        <div className="grocery-items">
          {items.map((item) => (
            <div className="grocery-row" key={item.name}>
              <div className="item-avatar">{(LABELS[item.name] || item.name).slice(0, 1).toUpperCase()}</div>
              <div className="item-info"><strong>{LABELS[item.name] || item.name}</strong><span>{item.unit}</span></div>
              <div className="quantity-controls">
                <button aria-label={`Decrease ${item.name}`} onClick={() => onChangeQuantity(item, -1)}><Minus size={14} /></button>
                <span>{item.quantity}</span>
                <button aria-label={`Increase ${item.name}`} onClick={() => onChangeQuantity(item, 1)}><Plus size={14} /></button>
              </div>
              <button className="remove-button" aria-label={`Remove ${item.name}`} onClick={() => onRemove(item)}><Trash2 size={16} /></button>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
