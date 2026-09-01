import "package:flutter/material.dart";
import "package:go_router/go_router.dart";
import "../../../../core/theme/app_theme.dart";

class OnboardingScreen extends StatelessWidget {
  const OnboardingScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(
            children: [
              const Spacer(),
              const Icon(Icons.explore_rounded, size: 96, color: AppTheme.primary),
              const SizedBox(height: 24),
              Text("Descubre Oruro a tu manera", style: Theme.of(context).textTheme.headlineMedium, textAlign: TextAlign.center),
              const SizedBox(height: 12),
              Text(
                "Dinos tus días, presupuesto e intereses, y generamos un itinerario turístico personalizado para ti.",
                textAlign: TextAlign.center,
                style: Theme.of(context).textTheme.bodyLarge,
              ),
              const Spacer(),
              SizedBox(
                width: double.infinity,
                child: ElevatedButton(
                  onPressed: () => context.go("/register"),
                  child: const Text("Comenzar"),
                ),
              ),
              const SizedBox(height: 12),
              TextButton(
                onPressed: () => context.go("/login"),
                child: const Text("Ya tengo una cuenta"),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
