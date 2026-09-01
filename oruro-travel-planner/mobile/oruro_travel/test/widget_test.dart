import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:oruro_travel/main.dart';

void main() {
  testWidgets('La app arranca y muestra la pantalla de splash', (tester) async {
    await tester.pumpWidget(const ProviderScope(child: OruroTravelApp()));
    await tester.pump();
    expect(find.text('Oruro Travel Planner'), findsOneWidget);
  });
}
