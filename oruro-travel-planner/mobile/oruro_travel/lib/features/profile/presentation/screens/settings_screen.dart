import "package:flutter/material.dart";

class SettingsScreen extends StatelessWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Configuración")),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: const [
          ListTile(leading: Icon(Icons.language), title: Text("Idioma"), subtitle: Text("Español")),
          ListTile(leading: Icon(Icons.dark_mode_outlined), title: Text("Tema"), subtitle: Text("Claro (por defecto)")),
          ListTile(leading: Icon(Icons.info_outline), title: Text("Acerca de"), subtitle: Text("Oruro Travel Planner v1.0.0")),
        ],
      ),
    );
  }
}
