<script>
  import { onMount } from "svelte";
  import { apiGet, apiPatch, apiPost } from "../lib/api.js";

  import {
    cart,
    cartCount,
    cartTotal,
    addToCart,
    setQty,
    clearCart,
  } from "../stores/cart.js";

  // existing state...
  let showCart = false;
  let orderError = "";
  let ordering = false;

  let loading = true;
  let error = "";
  let products = [];

  // modal state
  let showModal = false;
  let saving = false;
  let formError = "";

  // edit state
  let editingProduct = null;

  // form fields
  let name = "";
  let price = "";
  let stock = "0";

  async function load() {
    loading = true;
    error = "";
    try {
      products = await apiGet("/api/products/");
    } catch (e) {
      error = e.message ?? "Unknown error";
    } finally {
      loading = false;
    }
  }
  function openCreate() {
    editingProduct = null;
    formError = "";
    name = "";
    price = "";
    stock = "0";
    showModal = true;
  }

  function openEdit(p) {
    editingProduct = p;
    formError = "";
    name = p.name;
    price = String(p.price);
    stock = String(p.stock);
    showModal = true;
  }

  function closeModal() {
    if (!saving) showModal = false;
  }

  async function saveProduct() {
    formError = "";

    const trimmed = name.trim();
    if (!trimmed) return (formError = "Name is required.");

    const parsedPrice = Number(price);
    if (!price || Number.isNaN(parsedPrice) || parsedPrice <= 0) {
      return (formError = "Price must be a number greater than 0.");
    }

    const parsedStock = Number(stock);
    if (!Number.isInteger(parsedStock) || parsedStock < 0) {
      return (formError = "Stock must be an integer >= 0.");
    }

    saving = true;
    try {
      const payload = {
        name: trimmed,
        price: parsedPrice.toFixed(2),
        stock: parsedStock,
      };

      if (editingProduct) {
        await apiPatch(`/api/products/${editingProduct.id}/`, payload);
      } else {
        await apiPost("/api/products/", payload);
      }

      showModal = false;
      editingProduct = null;
      await load();
    } catch (e) {
      formError = e.message ?? "Failed to save product";
    } finally {
      saving = false;
    }
  }
  async function placeOrder() {
    orderError = "";
    ordering = true;

    try {
      const payload = {
        items: $cart.map((i) => ({
          product_id: i.product.id,
          quantity: i.qty,
        })),
      };

      const created = await apiPost("/api/orders/", payload);

      // success:
      clearCart();
      showCart = false;

      // refresh products so stock updates in table
      await load();

      // optional: quick feedback
      alert(`Orden creada (#${created.id}). Total confirmado en backend.`);
    } catch (e) {
      orderError = e.message ?? "No se pudo crear la orden";
    } finally {
      ordering = false;
    }
  }

  onMount(load);
</script>

<h2>Productos</h2>
<div class="toolbar">
  <button class="primary" on:click={openCreate}> + Agregar producto </button>
  <button on:click={() => (showCart = true)}>
    🛒 Ver carrito ({$cartCount})
  </button>

  <button on:click={clearCart} disabled={$cartCount === 0}>
    🧹 Limpiar carrito
  </button>
</div>

{#if loading}
  <p>Cargando...</p>
{:else if error}
  <div style="padding: 12px; border: 1px solid #f00; border-radius: 8px;">
    <strong>Error:</strong>
    {error}
    <div style="margin-top: 8px;">
      <button on:click={load}>Reintentar</button>
    </div>
  </div>
{:else if products.length === 0}
  <p>No hay productos.</p>
{:else}
  <table style="width: 100%; border-collapse: collapse;">
    <thead>
      <tr>
        <th
          style="text-align:left; padding: 8px; border-bottom: 1px solid #ddd;"
          >ID</th
        >
        <th
          style="text-align:left; padding: 8px; border-bottom: 1px solid #ddd;"
          >Nombre</th
        >
        <th
          style="text-align:right; padding: 8px; border-bottom: 1px solid #ddd;"
          >Precio</th
        >
        <th
          style="text-align:right; padding: 8px; border-bottom: 1px solid #ddd;"
          >Stock</th
        >
        <th
          style="text-align:right; padding: 8px; border-bottom: 1px solid #ddd;"
          >Acciones</th
        >
        <th
          style="text-align:left; padding: 8px; border-bottom: 1px solid #ddd;"
          >Carrito</th
        >
      </tr>
    </thead>
    <tbody>
      {#each products as p}
        <tr>
          <td style="padding: 8px; border-bottom: 1px solid #eee;">{p.id}</td>
          <td style="padding: 8px; border-bottom: 1px solid #eee;">{p.name}</td>
          <td
            style="padding: 8px; border-bottom: 1px solid #eee; text-align:right;"
          >
            {p.price}
          </td>
          <td
            style="padding: 8px; border-bottom: 1px solid #eee; text-align:right;"
          >
            {p.stock}
          </td>
          <td
            style="padding: 8px; border-bottom: 1px solid #eee; text-align:right;"
          >
            <button on:click={() => openEdit(p)}>Editar</button>
          </td>
          <td style="padding: 8px; border-bottom: 1px solid #eee;">
            <button on:click={() => addToCart(p)} disabled={p.stock <= 0}>
              Agregar
            </button>
          </td>
        </tr>
      {/each}
    </tbody>
  </table>
{/if}
{#if showModal}
  <div class="backdrop" on:click={closeModal}>
    <div class="modal" on:click|stopPropagation>
      <h3>{editingProduct ? "Editar producto" : "Nuevo producto"}</h3>

      {#if formError}
        <div class="alert">{formError}</div>
      {/if}

      <label>
        Nombre
        <input bind:value={name} />
      </label>

      <label>
        Precio
        <input bind:value={price} inputmode="decimal" />
      </label>

      <label>
        Stock
        <input bind:value={stock} inputmode="numeric" />
      </label>

      <div class="actions">
        <button on:click={closeModal} disabled={saving}>Cancelar</button>
        <button class="primary" on:click={saveProduct} disabled={saving}>
          {saving ? "Guardando..." : editingProduct ? "Guardar" : "Crear"}
        </button>
      </div>
    </div>
  </div>
{/if}
{#if showCart}
  <div class="backdrop" on:click={() => (showCart = false)}>
    <div class="modal" on:click|stopPropagation>
      <h3>Carrito</h3>

      {#if orderError}
        <div class="alert">{orderError}</div>
      {/if}

      {#if $cart.length === 0}
        <p>No hay items en el carrito.</p>
      {:else}
        <table style="width:100%; border-collapse:collapse;">
          <thead>
            <tr>
              <th
                style="text-align:left; padding:8px; border-bottom:1px solid #ddd;"
                >Producto</th
              >
              <th
                style="text-align:right; padding:8px; border-bottom:1px solid #ddd;"
                >Precio</th
              >
              <th
                style="text-align:right; padding:8px; border-bottom:1px solid #ddd;"
                >Qty</th
              >
              <th
                style="text-align:right; padding:8px; border-bottom:1px solid #ddd;"
                >Subtotal</th
              >
            </tr>
          </thead>
          <tbody>
            {#each $cart as item}
              <tr>
                <td style="padding:8px; border-bottom:1px solid #eee;">
                  {item.product.name}
                </td>
                <td
                  style="padding:8px; border-bottom:1px solid #eee; text-align:right;"
                >
                  {item.product.price}
                </td>
                <td
                  style="padding:8px; border-bottom:1px solid #eee; text-align:right;"
                >
                  <input
                    style="width:70px; text-align:right;"
                    type="number"
                    min="0"
                    step="1"
                    value={item.qty}
                    on:input={(e) =>
                      setQty(item.product.id, Number(e.target.value))}
                  />
                </td>
                <td
                  style="padding:8px; border-bottom:1px solid #eee; text-align:right;"
                >
                  {(Number(item.product.price) * item.qty).toFixed(2)}
                </td>
              </tr>
            {/each}
          </tbody>
        </table>

        <div style="margin-top:12px; text-align:right;">
          <strong>Total: {$cartTotal.toFixed(2)}</strong>
        </div>
      {/if}

      <div class="actions">
        <button on:click={clearCart} disabled={$cartCount === 0 || ordering}>
          Limpiar
        </button>

        <button on:click={() => (showCart = false)} disabled={ordering}>
          Cerrar
        </button>

        <button
          class="primary"
          on:click={placeOrder}
          disabled={$cartCount === 0 || ordering}
        >
          {ordering ? "Ordenando..." : "Realizar orden"}
        </button>
      </div>
    </div>
  </div>
{/if}

<style>
  .backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.4);
    display: grid;
    place-items: center;
    padding: 16px;
    z-index: 9999;
  }

  .modal {
    width: min(520px, 100%);
    background: white;
    border: 1px solid #ddd;
    border-radius: 12px;
    padding: 16px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
  }

  .actions {
    display: flex;
    justify-content: flex-end;
    gap: 8px;
    margin-top: 16px;
  }

  label {
    display: grid;
    gap: 6px;
    margin-top: 12px;
    font-size: 14px;
  }

  input {
    padding: 10px 12px;
    border: 1px solid #ddd;
    border-radius: 8px;
    font-size: 14px;
  }
  .toolbar {
	margin: 12px 0 16px;
	display: flex;
	gap: 8px;
	justify-content: flex-end;
	flex-wrap: wrap;
  }
</style>
