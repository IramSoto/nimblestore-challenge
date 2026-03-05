<script>
  import { onMount } from "svelte";
  import { apiGet, apiPost } from "../lib/api.js";

  let loading = true;
  let error = "";
  let orders = [];

  let expanded = new Set();

  let actionLoading = new Set();
  let actionErrorById = new Map();

  async function loadOrders() {
    loading = true;
    error = "";
    try {
      orders = await apiGet("/api/orders/");
    } catch (e) {
      error = e.message ?? "Failed to load orders";
    } finally {
      loading = false;
    }
  }

  function toggle(orderId) {
    if (expanded.has(orderId)) expanded.delete(orderId);
    else expanded.add(orderId);
    expanded = new Set(expanded);
  }

  function statusBadgeClass(status) {
    const s = (status || "").toUpperCase();
    if (s === "PENDING") return "badge pending";
    if (s === "CANCELLED") return "badge cancelled";
    if (s === "FULFILLED") return "badge fulfilled";
    return "badge";
  }

  async function cancelOrder(orderId) {
    actionErrorById.delete(orderId);
    actionErrorById = new Map(actionErrorById);

    actionLoading.add(orderId);
    actionLoading = new Set(actionLoading);

    try {
      await apiPost(`/api/orders/${orderId}/cancel/`, {});
      await loadOrders();
    } catch (e) {
      actionErrorById.set(orderId, e.message ?? "Failed to cancel order");
      actionErrorById = new Map(actionErrorById);
    } finally {
      actionLoading.delete(orderId);
      actionLoading = new Set(actionLoading);
    }
  }

  async function acceptOrder(orderId) {
    actionErrorById.delete(orderId);
    actionErrorById = new Map(actionErrorById);

    actionLoading.add(orderId);
    actionLoading = new Set(actionLoading);

    try {
      const updated = await apiPost(`/api/orders/${orderId}/fulfill/`, {});
      orders = orders.map((o) => (o.id === orderId ? updated : o));
    } catch (e) {
      actionErrorById.set(orderId, e.message ?? "Failed to fulfill order");
      actionErrorById = new Map(actionErrorById);
    } finally {
      actionLoading.delete(orderId);
      actionLoading = new Set(actionLoading);
    }
  }

  onMount(loadOrders);
</script>

<h2>Órdenes</h2>

{#if loading}
  <p>Cargando...</p>
{:else if error}
  <div class="alert">
    <strong>Error:</strong>
    {error}
    <div style="margin-top: 8px;">
      <button on:click={loadOrders}>Reintentar</button>
    </div>
  </div>
{:else if orders.length === 0}
  <p>No hay órdenes todavía.</p>
{:else}
  <table class="table">
    <thead>
      <tr>
        <th style="width: 60px;"></th>
        <th>ID</th>
        <th>Status</th>
        <th>Creada</th>
        <th style="text-align:right;">Total</th>
        <th>Acciones</th>
      </tr>
    </thead>

    <tbody>
      {#each orders as o (o.id)}
        <tr>
          <td>
            <button class="icon" on:click={() => toggle(o.id)}>
              {#if expanded.has(o.id)}▾{:else}▸{/if}
            </button>
          </td>

          <td>#{o.id}</td>

          <td>
            <span class={statusBadgeClass(o.status)}>{o.status}</span>
          </td>

          <td>{new Date(o.created_at).toLocaleString()}</td>

          <td style="text-align:right;">
            {Number(o.total).toFixed(2)}
          </td>

          <td class="actionsCell">
            <button
              on:click={() => cancelOrder(o.id)}
              disabled={actionLoading.has(o.id) ||
                (o.status || "").toUpperCase() !== "PENDING"}
              title="Solo puedes cancelar órdenes PENDING"
            >
              {#if actionLoading.has(o.id)}Cancelando...{:else}Cancelar{/if}
            </button>

            <button
              class="primary"
              on:click={() => acceptOrder(o.id)}
              disabled={actionLoading.has(o.id) ||
                (o.status || "").toUpperCase() !== "PENDING"}
              title="Marcar orden como FULFILLED"
            >
              {#if actionLoading.has(o.id)}Procesando...{:else}Aceptar{/if}
            </button>
          </td>
        </tr>

        {#if expanded.has(o.id)}
          <tr class="detailRow">
            <td colspan="6">
              {#if actionErrorById.get(o.id)}
                <div class="alert">
                  <strong>Error:</strong>
                  {actionErrorById.get(o.id)}
                </div>
              {/if}

              <div class="detailBox">
                <strong>Items</strong>

                {#if o.items && o.items.length > 0}
                  <table class="table inner">
                    <thead>
                      <tr>
                        <th>Producto</th>
                        <th style="text-align:right;">Precio</th>
                        <th style="text-align:right;">Qty</th>
                        <th style="text-align:right;">Subtotal</th>
                      </tr>
                    </thead>
                    <tbody>
                      {#each o.items as it (it.id)}
                        <tr>
                          <td>{it.product?.name}</td>
                          <td style="text-align:right;"
                            >{Number(it.unit_price).toFixed(2)}</td
                          >
                          <td style="text-align:right;">{it.quantity}</td>
                          <td style="text-align:right;">
                            {Number(it.line_total).toFixed(2)}
                          </td>
                        </tr>
                      {/each}
                    </tbody>
                  </table>
                {:else}
                  <p style="margin: 8px 0;">No hay items.</p>
                {/if}

                <div style="text-align:right; margin-top: 10px;">
                  <strong>Total: {Number(o.total).toFixed(2)}</strong>
                </div>
              </div>
            </td>
          </tr>
        {/if}
      {/each}
    </tbody>
  </table>
{/if}

<style>
  .table {
    width: 100%;
    border-collapse: collapse;
  }
  .table th,
  .table td {
    padding: 8px;
    border-bottom: 1px solid #eee;
    text-align: left;
    vertical-align: top;
  }
  .table.inner th,
  .table.inner td {
    border-bottom: 1px solid #f0f0f0;
  }

  .icon {
    border: 1px solid #ddd;
    background: white;
    border-radius: 8px;
    padding: 4px 8px;
    cursor: pointer;
  }

  .actionsCell {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }

  .primary {
    border-color: #999;
    font-weight: 600;
  }

  .badge {
    display: inline-block;
    padding: 4px 8px;
    border-radius: 999px;
    border: 1px solid #ddd;
    font-size: 12px;
  }
  .badge.pending {
    border-color: #999;
  }
  .badge.cancelled {
    border-color: #c00;
  }
  .badge.fulfilled {
    border-color: #0a0;
  }

  .detailRow td {
    background: #fafafa;
  }

  .detailBox {
    border: 1px solid #e5e5e5;
    background: white;
    border-radius: 12px;
    padding: 12px;
  }

  .alert {
    padding: 10px 12px;
    border: 1px solid #f00;
    border-radius: 8px;
    margin: 8px 0;
  }
</style>
