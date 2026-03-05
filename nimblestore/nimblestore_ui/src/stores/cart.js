import { writable, derived } from "svelte/store";

export const cart = writable([]);

export function addToCart(product) {
  cart.update((items) => {
    const found = items.find((i) => i.product.id === product.id);
    if (found) {
      return items.map((i) =>
        i.product.id === product.id ? { ...i, qty: i.qty + 1 } : i
      );
    }
    return [...items, { product, qty: 1 }];
  });
}

export function setQty(productId, qty) {
  cart.update((items) => {
    const q = Math.max(0, Math.floor(qty || 0));
    if (q === 0) return items.filter((i) => i.product.id !== productId);
    return items.map((i) => (i.product.id === productId ? { ...i, qty: q } : i));
  });
}

export function clearCart() {
  cart.set([]);
}

export const cartCount = derived(cart, ($cart) =>
  $cart.reduce((sum, i) => sum + i.qty, 0)
);

export const cartTotal = derived(cart, ($cart) =>
  $cart.reduce((sum, i) => sum + Number(i.product.price) * i.qty, 0)
);