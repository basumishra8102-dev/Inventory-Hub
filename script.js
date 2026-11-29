
const API_URL = "/api/products";

const productForm = document.getElementById("productForm");
const productTable = document.getElementById("productTable");
const searchInput = document.getElementById("search");
const message = document.getElementById("message");

let products = [];
let searchTimer;

// Escape HTML to prevent unsafe user content from being inserted
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}

// API request helper
async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options.headers
        }
    });

    const result = await response.json();

    if (!response.ok || !result.success) {
        throw new Error(result.message || "Something went wrong.");
    }

    return result;
}

// Show message
function showMessage(text, success = true) {
    message.textContent = text;
    message.style.color = success ? "green" : "red";
}

// Load dashboard
async function loadDashboard() {
    try {
        const result = await apiRequest("/api/dashboard");
        const stats = result.data;

        document.getElementById("totalProducts").textContent =
            stats.total_products;

        document.getElementById("totalStock").textContent =
            stats.total_stock;

        document.getElementById("lowStock").textContent =
            stats.low_stock;

        document.getElementById("inventoryValue").textContent =
            "₹" + Number(stats.inventory_value).toLocaleString("en-IN", {
                maximumFractionDigits: 2
            });

    } catch (error) {
        showMessage(error.message, false);
    }
}

// Load products
async function loadProducts(search = "") {
    try {
        const result = await apiRequest(
            `${API_URL}?search=${encodeURIComponent(search)}`
        );

        products = result.data;
        renderProducts();
        await loadDashboard();

    } catch (error) {
        productTable.innerHTML =
            `<tr><td colspan="7">${escapeHTML(error.message)}</td></tr>`;
    }
}

// Display products
function renderProducts() {
    if (products.length === 0) {
        productTable.innerHTML =
            `<tr><td colspan="7">No products found.</td></tr>`;
        return;
    }

    productTable.innerHTML = products.map(product => {
        const lowStock = product.quantity <= 5;

        return `
            <tr>
                <td>${product.id}</td>
                <td>${escapeHTML(product.name)}</td>
                <td>${escapeHTML(product.category)}</td>
                <td>₹${Number(product.price).toFixed(2)}</td>
                <td>${product.quantity}</td>
                <td class="${lowStock ? "low-stock" : "in-stock"}">
                    ${lowStock ? "Low Stock" : "In Stock"}
                </td>
                <td>
                    <button class="edit-btn"
                        data-action="edit"
                        data-id="${product.id}">
                        Edit
                    </button>

                    <button class="delete-btn"
                        data-action="delete"
                        data-id="${product.id}">
                        Delete
                    </button>
                </td>
            </tr>
        `;
    }).join("");
}

// Add or update product
productForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const id = document.getElementById("productId").value;

    const product = {
        name: document.getElementById("name").value.trim(),
        category: document.getElementById("category").value.trim(),
        price: document.getElementById("price").value,
        quantity: document.getElementById("quantity").value
    };

    if (
        !product.name ||
        !product.category ||
        product.price === "" ||
        product.quantity === "" ||
        !Number.isFinite(Number(product.price)) ||
        !Number.isSafeInteger(Number(product.quantity)) ||
        Number(product.price) < 0 ||
        Number(product.quantity) < 0
    ) {
        showMessage("Please enter valid product details.", false);
        return;
    }

    try {
        const url = id ? `${API_URL}/${id}` : API_URL;

        const result = await apiRequest(url, {
            method: id ? "PUT" : "POST",
            body: JSON.stringify(product)
        });

        showMessage(result.message);
        resetForm();
        await loadProducts(searchInput.value.trim());

    } catch (error) {
        showMessage(error.message, false);
    }
});

// Edit or delete using event delegation
productTable.addEventListener("click", async function(event) {
    const button = event.target.closest("button[data-action]");

    if (!button) return;

    const id = Number(button.dataset.id);
    const action = button.dataset.action;

    const product = products.find(item => item.id === id);

    if (!product) return;

    if (action === "edit") {
        document.getElementById("productId").value = product.id;
        document.getElementById("name").value = product.name;
        document.getElementById("category").value = product.category;
        document.getElementById("price").value = product.price;
        document.getElementById("quantity").value = product.quantity;

        document.getElementById("formTitle").textContent = "Update Product";
        document.getElementById("submitButton").textContent = "Update Product";
        document.getElementById("cancelEdit").hidden = false;

        window.scrollTo({ top: 0, behavior: "smooth" });
    }

    if (action === "delete") {
        if (!confirm("Are you sure you want to delete this product?")) {
            return;
        }

        try {
            const result = await apiRequest(`${API_URL}/${id}`, {
                method: "DELETE"
            });

            showMessage(result.message);
            await loadProducts(searchInput.value.trim());

        } catch (error) {
            showMessage(error.message, false);
        }
    }
});

// Reset form
function resetForm() {
    productForm.reset();

    document.getElementById("productId").value = "";
    document.getElementById("formTitle").textContent = "Add New Product";
    document.getElementById("submitButton").textContent = "Add Product";
    document.getElementById("cancelEdit").hidden = true;
}

document.getElementById("cancelEdit").addEventListener("click", resetForm);

// Search with debounce to reduce unnecessary API requests
searchInput.addEventListener("input", function() {
    clearTimeout(searchTimer);

    searchTimer = setTimeout(() => {
        loadProducts(searchInput.value.trim());
    }, 300);
});

// Initial application load
loadProducts();
