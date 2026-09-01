import "package:flutter/material.dart";

/// Pantalla preparada para integración real con el flujo de recuperación
/// de contraseña. El backend expone /auth/* para login/registro/refresh;
/// para producción se recomienda añadir un endpoint de envío de correo
/// con token de recuperación (ver docs/API.md, sección "Próximos pasos").
class ForgotPasswordScreen extends StatefulWidget {
  const ForgotPasswordScreen({super.key});

  @override
  State<ForgotPasswordScreen> createState() => _ForgotPasswordScreenState();
}

class _ForgotPasswordScreenState extends State<ForgotPasswordScreen> {
  final _emailCtrl = TextEditingController();
  bool _sent = false;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Recuperar contraseña")),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: _sent
            ? const Center(child: Text("Si el correo existe, se enviarán instrucciones. (flujo preparado para integración real de envío de correo)"))
            : Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text("Ingresa tu correo y te enviaremos instrucciones."),
                  const SizedBox(height: 16),
                  TextField(
                    controller: _emailCtrl,
                    decoration: const InputDecoration(labelText: "Correo electrónico"),
                  ),
                  const SizedBox(height: 24),
                  ElevatedButton(
                    onPressed: () => setState(() => _sent = true),
                    child: const Text("Enviar instrucciones"),
                  ),
                ],
              ),
      ),
    );
  }
}
