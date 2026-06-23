const categorySelect = document.querySelector("#category");
const limitSelect = document.querySelector("#limit");
const productsBody = document.querySelector("#products");
const emptyState = document.querySelector("#empty");
const nextButton = document.querySelector("#next");
const resetButton = document.querySelector("#reset");

let nextCursor = null;
let loading = false;

function formatDate(value) {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

function rowTemplate(product) {
  return `
    <tr>
      <td>${product.name}</td>
      <td>${product.category}</td>
      <td>$${Number(product.price).toFixed(2)}</td>
      <td>${formatDate(product.created_at)}</td>
      <td title="${product.id}">${product.id}</td>
    </tr>
  `;
}

async function loadCategories() {
  const response = await fetch("/categories");
  const data = await response.json();
  for (const category of data.categories) {
    const option = document.createElement("option");
    option.value = category;
    option.textContent = category;
    categorySelect.append(option);
  }
}

async function loadProducts({ reset = false } = {}) {
  if (loading) return;
  loading = true;
  nextButton.disabled = true;
  resetButton.disabled = true;

  if (reset) {
    nextCursor = null;
    productsBody.innerHTML = "";
  }

  const params = new URLSearchParams({
    limit: limitSelect.value,
  });
  if (categorySelect.value) params.set("category", categorySelect.value);
  if (nextCursor) params.set("cursor", nextCursor);

  try {
    const response = await fetch(`/products?${params.toString()}`);
    if (!response.ok) throw new Error(await response.text());
    const data = await response.json();
    productsBody.insertAdjacentHTML("beforeend", data.items.map(rowTemplate).join(""));
    nextCursor = data.next_cursor;
    emptyState.hidden = productsBody.children.length > 0;
  } finally {
    loading = false;
    nextButton.disabled = !nextCursor;
    resetButton.disabled = false;
  }
}

categorySelect.addEventListener("change", () => loadProducts({ reset: true }));
limitSelect.addEventListener("change", () => loadProducts({ reset: true }));
nextButton.addEventListener("click", () => loadProducts());
resetButton.addEventListener("click", () => loadProducts({ reset: true }));

loadCategories().then(() => loadProducts({ reset: true }));
