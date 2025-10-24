$(document).ready(function () {
  // Quitar producto desde carrito vía AJAX
  $(document).on('click', '.btn-quitar', function (e) {
    e.preventDefault();
    const productId = this.dataset.id;
    console.log("CLICK DETECTADO en btn-quitar", productId);

    const formCarrito = document.getElementById("form-carrito");
    const removeUrl = formCarrito.dataset.removeUrl;

    const formData = new FormData();
    formData.append("product_id", productId);
    formData.append(
        "csrfmiddlewaretoken",
        document.querySelector('[name=csrfmiddlewaretoken]').value
    );

    fetch(removeUrl, {
        method: "POST",
        body: formData,
        headers: { "X-Requested-With": "XMLHttpRequest" }
    })
    .then(r => r.json())
    .then(data => {
        console.log("Respuesta JSON:", data);
        if (data.status === "ok") {
          // Eliminar bloque del DOM
          const bloque = this.closest(".producto-carrito");
          console.log("Bloque a eliminar:", bloque);
          if (bloque) bloque.remove();

          // Recalcular total general
          let totalGeneral = 0;
          document.querySelectorAll(".cantidad-input").forEach(input => {
              const cantidad = parseInt(input.value) || 0;
              const precio = parseFloat(input.dataset.precio);
              totalGeneral += cantidad * precio;
          });
          document.getElementById("total-general").textContent = `$${totalGeneral.toFixed(2)}`;

          const btnInWishlistPage = document.querySelector(`.btn-quitar-wp[data-id="${productId}"]`);
          console.log("Botón en wishlist encontrado:", btnInWishlistPage);

          if (btnInWishlistPage) {
              // Cambiar clases
              btnInWishlistPage.classList.remove("btn-danger");
              btnInWishlistPage.classList.add("btn-secondary");

              // Cambiar contenido si deseas (icono sigue igual en este caso)
              btnInWishlistPage.innerHTML = '<i class="fas fa-shopping-cart"></i>';

              // Cambiar input oculto dentro del mismo formulario
              const form = btnInWishlistPage.closest("form");
              if (form) {
                  const inputRemove = form.querySelector('input[name="remove_cart"]');

                  if (inputRemove) {
                      inputRemove.name = "add_cart";  // cambiar el nombre
                      inputRemove.value = "add";      // cambiar el valor
                  }
              }

              // También cambiar la clase del botón para que luego funcione como "añadir"
              btnInWishlistPage.classList.remove("btn-quitar-wp");
              btnInWishlistPage.classList.add("btn-aniadir-wp");
          }
        }
    })
    .catch(err => console.error("Error al eliminar producto", err));
  });

  $('#miModal').on('shown.bs.modal', function () {
    console.log("Modal abierto, inicializando carrito");

    const formCarrito = document.getElementById("form-carrito");
    const totalGeneralElem = document.getElementById("total-general");
    const btnGuardar = document.getElementById("btn-guardar");

    if (!formCarrito || !totalGeneralElem || !btnGuardar) {
      console.warn("Elementos del carrito no encontrados");
      return;
    }

    let valoresIniciales = {};

    function inicializarValores() {
      valoresIniciales = {};
      formCarrito.querySelectorAll(".cantidad-input").forEach(input => {
        valoresIniciales[input.dataset.productoId] = input.value;
      });
      console.log("Valores iniciales guardados:", valoresIniciales);
    }

    function actualizarTotales() {
      let totalGeneral = 0;
      formCarrito.querySelectorAll(".cantidad-input").forEach(input => {
        const cantidad = parseInt(input.value) || 0;
        const precio = parseFloat(input.dataset.precio);
        const productoId = input.dataset.productoId;

        const total = cantidad * precio;
        const totalElem = document.getElementById(`total-${productoId}`);
        if (totalElem) {
          totalElem.textContent = `$${total.toFixed(2)}`;
          console.log(`Producto ${productoId}: cantidad=${cantidad}, precio=${precio}, total=${total.toFixed(2)}`);
        }

        totalGeneral += total;
      });
      totalGeneralElem.textContent = `$${totalGeneral.toFixed(2)}`;
      console.log(`Total general actualizado: $${totalGeneral.toFixed(2)}`);
    }

    inicializarValores();
    actualizarTotales();

    // Detectar cambios en cantidades para modificar precio total por producto y del carrito
    $('#form-carrito').off('input', '.cantidad-input');
    $('#form-carrito').on('input', '.cantidad-input', function () {
      console.log("Input modificado:", this.dataset.productoId, "Nuevo valor:", this.value);

      actualizarTotales();

      const cambios = Array.from(formCarrito.querySelectorAll(".cantidad-input")).some(input =>
        parseInt(input.value) !== parseInt(valoresIniciales[input.dataset.productoId])
      );

      console.log("¿Hay cambios respecto a valores iniciales?:", cambios);
      btnGuardar.style.display = cambios ? "inline-block" : "none";
    });

    // Guardar cambios vía AJAX
    formCarrito.addEventListener("submit", function (e) {
      e.preventDefault();
      btnGuardar.disabled = true;
      btnGuardar.textContent = "Guardando...";

      const updateUrl = formCarrito.dataset.updateUrl;

      fetch(updateUrl, {
        method: "POST",
        body: new FormData(formCarrito),
        headers: { "X-Requested-With": "XMLHttpRequest" }
      })
        .then(response => response.json())
        .then(() => {
          inicializarValores();
          btnGuardar.style.display = "none";
          btnGuardar.disabled = false;
          btnGuardar.textContent = "Guardar Cambios";
          console.log("Cambios guardados correctamente");
        })
        .catch(() => {
          alert("Error al guardar cambios");
          btnGuardar.disabled = false;
          btnGuardar.textContent = "Guardar Cambios";
        });
    });

  });
});