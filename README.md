## Decisiones de diseño

La primera decisión importante fue la estructura de la base de datos. El sistema tiene dos entidades principales: **Product** y **Order**. Sin embargo, una orden puede contener varios productos y un mismo producto puede aparecer en diferentes órdenes. Debido a esto, una relación directa entre estas dos tablas no era suficiente.

Para resolverlo se creó una tabla intermedia (**OrderItem**) que funciona como puente entre órdenes y productos. Esta tabla permite que una orden tenga varios productos y que un producto pueda estar presente en múltiples órdenes. Además, esta tabla también ayuda a resolver uno de los problemas planteados en el ejercicio: que el precio de un producto no cambie históricamente. Para esto se agregó un campo `unit_price` dentro de `OrderItem`, el cual almacena el precio del producto en el momento en que se crea la orden. De esta forma, si el precio del producto cambia en el futuro, las órdenes antiguas mantienen el valor correcto.

Otro problema importante a resolver era evitar la **sobreventa de productos cuando el stock es bajo**. Inicialmente consideré implementar un sistema de cola o una lista de entrada para manejar las solicitudes de compra, pero esto agregaba más complejidad de la necesaria para los objetivos de este proyecto.

La solución que se eligió fue utilizar **transacciones en la base de datos junto con bloqueo de filas**. Cuando se crea una orden, los productos involucrados se consultan utilizando `select_for_update`, lo que bloquea temporalmente esas filas durante la transacción. Esto hace que las transacciones se ejecuten de forma ordenada cuando intentan modificar el mismo registro de producto, evitando así que varias solicitudes consuman el mismo stock al mismo tiempo. Con este enfoque se logra mantener la consistencia del inventario y se evita la sobreventa.

El proyecto fue pensado de forma sencilla, cumpliendo con los requerimientos principales y permitiendo realizar un CRUD casi completo tanto de productos como de órdenes.

Del lado del frontend se implementaron algunas validaciones básicas para mejorar la experiencia del usuario. Por ejemplo, si un producto no tiene stock disponible, el usuario no puede agregarlo al carrito. De igual forma, si una orden ya fue aceptada (fulfilled), la interfaz no permite cancelarla.

Sin embargo, estas validaciones también existen en el backend. Aunque el frontend previene ciertas acciones, el backend vuelve a validarlas para asegurar que las reglas de negocio se cumplan incluso si alguien interactúa directamente con la API. Considero que esta redundancia es valiosa para evitar estados inválidos o errores inesperados.

Debido al tiempo limitado del ejercicio y al objetivo de demostrar la solución técnica, no se implementó un sistema completo de autenticación y autorización. En una versión más completa de la aplicación sería recomendable separar los roles de usuario, por ejemplo entre clientes y administradores, de forma que cada uno tenga diferentes permisos y acceso a distintas funcionalidades dentro del sistema.

Finalmente, aunque la interfaz web no fue diseñada con un enfoque estético detallado, sí se buscó que fuera **clara y fácil de entender**. La prioridad fue que la información fuera fácil de encontrar y que navegar por la aplicación fuera sencillo, permitiendo probar rápidamente las funcionalidades principales del sistema.