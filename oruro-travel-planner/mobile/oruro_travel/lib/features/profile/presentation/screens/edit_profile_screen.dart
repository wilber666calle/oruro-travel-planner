import "package:flutter/material.dart";
import "package:flutter_riverpod/flutter_riverpod.dart";
import "../../../auth/presentation/providers/auth_provider.dart";
import "../../../auth/data/datasources/auth_remote_datasource.dart";

class EditProfileScreen extends ConsumerStatefulWidget {
  const EditProfileScreen({super.key});

  @override
  ConsumerState<EditProfileScreen> createState() => _EditProfileScreenState();
}

class _EditProfileScreenState extends ConsumerState<EditProfileScreen> {
  late final TextEditingController _nameCtrl;
  bool _saving = false;

  @override
  void initState() {
    super.initState();
    _nameCtrl = TextEditingController(text: ref.read(authProvider).user?.fullName ?? "");
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Editar perfil")),
      body: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            TextField(controller: _nameCtrl, decoration: const InputDecoration(labelText: "Nombre completo")),
            const SizedBox(height: 20),
            ElevatedButton(
              onPressed: _saving
                  ? null
                  : () async {
                      setState(() => _saving = true);
                      await AuthRemoteDatasource().updateProfile(_nameCtrl.text.trim());
                      setState(() => _saving = false);
                      if (context.mounted) Navigator.of(context).pop();
                    },
              child: Text(_saving ? "Guardando..." : "Guardar cambios"),
            ),
          ],
        ),
      ),
    );
  }
}
