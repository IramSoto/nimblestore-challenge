<script>
  import Products from "./pages/Products.svelte";
  import Orders from "./pages/Orders.svelte";

  let active = "products";

  const pages = [
    { key: "products", label: "Productos" },
    { key: "orders", label: "Órdenes" }
  ];
</script>

<div class="app">
  <aside class="sidebar">
    <h1 class="logo">NimbleStore</h1>

    <nav class="nav">
      {#each pages as p}
        <button
          class:selected={active === p.key}
          on:click={() => (active = p.key)}
        >
          {p.label}
        </button>
      {/each}
    </nav>
  </aside>

  <main class="content">
    {#if active === "products"}
      <Products />
    {:else if active === "orders"}
      <Orders />
    {/if}
  </main>
</div>

<style>
  .app {
    display: grid;
    grid-template-columns: 220px 1fr;
    min-height: 100vh;
    font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
  }

  .sidebar {
    border-right: 1px solid #e5e5e5;
    padding: 16px;
  }

  .logo {
    margin: 0 0 16px;
    font-size: 18px;
  }

  .nav {
    display: grid;
    gap: 8px;
  }

  button {
    padding: 10px 12px;
    border: 1px solid #ddd;
    background: white;
    border-radius: 8px;
    cursor: pointer;
    text-align: left;
  }

  button.selected {
    border-color: #999;
    font-weight: 600;
  }

  .content {
    padding: 20px;
  }
</style>
