import "package:flutter_riverpod/flutter_riverpod.dart";
import "../../data/datasources/planner_remote_datasource.dart";
import "../../../../core/error/exceptions.dart";

final plannerDatasourceProvider = Provider((ref) => PlannerRemoteDatasource());

class PlannerFormState {
  final int days;
  final DateTime startDate;
  final String startTime;
  final String endTime;
  final double budgetBob;
  final Set<String> interests;
  final String? tourismType;

  const PlannerFormState({
    this.days = 1,
    required this.startDate,
    this.startTime = "09:00",
    this.endTime = "19:00",
    this.budgetBob = 200,
    this.interests = const {},
    this.tourismType,
  });

  PlannerFormState copyWith({
    int? days,
    DateTime? startDate,
    String? startTime,
    String? endTime,
    double? budgetBob,
    Set<String>? interests,
    String? tourismType,
  }) {
    return PlannerFormState(
      days: days ?? this.days,
      startDate: startDate ?? this.startDate,
      startTime: startTime ?? this.startTime,
      endTime: endTime ?? this.endTime,
      budgetBob: budgetBob ?? this.budgetBob,
      interests: interests ?? this.interests,
      tourismType: tourismType ?? this.tourismType,
    );
  }
}

class PlannerFormNotifier extends StateNotifier<PlannerFormState> {
  PlannerFormNotifier() : super(PlannerFormState(startDate: DateTime.now().add(const Duration(days: 1))));

  void setDays(int days) => state = state.copyWith(days: days);
  void setStartDate(DateTime date) => state = state.copyWith(startDate: date);
  void setStartTime(String t) => state = state.copyWith(startTime: t);
  void setEndTime(String t) => state = state.copyWith(endTime: t);
  void setBudget(double b) => state = state.copyWith(budgetBob: b);
  void setTourismType(String t) => state = state.copyWith(tourismType: t);

  void toggleInterest(String interest) {
    final current = Set<String>.from(state.interests);
    if (current.contains(interest)) {
      current.remove(interest);
    } else {
      current.add(interest);
    }
    state = state.copyWith(interests: current);
  }
}

final plannerFormProvider = StateNotifierProvider<PlannerFormNotifier, PlannerFormState>(
  (ref) => PlannerFormNotifier(),
);

class GenerateItineraryState {
  final bool isLoading;
  final PlannerGenerateResult? result;
  final String? errorMessage;

  const GenerateItineraryState({this.isLoading = false, this.result, this.errorMessage});

  GenerateItineraryState copyWith({bool? isLoading, PlannerGenerateResult? result, String? errorMessage}) {
    return GenerateItineraryState(
      isLoading: isLoading ?? this.isLoading,
      result: result ?? this.result,
      errorMessage: errorMessage,
    );
  }
}

class GenerateItineraryNotifier extends StateNotifier<GenerateItineraryState> {
  GenerateItineraryNotifier(this.ref) : super(const GenerateItineraryState());
  final Ref ref;

  Future<void> generate({bool save = true}) async {
    final form = ref.read(plannerFormProvider);
    state = state.copyWith(isLoading: true, errorMessage: null);
    try {
      final result = await ref.read(plannerDatasourceProvider).generate(
            days: form.days,
            startDate: "${form.startDate.year.toString().padLeft(4, "0")}-${form.startDate.month.toString().padLeft(2, "0")}-${form.startDate.day.toString().padLeft(2, "0")}",
            startTime: form.startTime,
            endTime: form.endTime,
            budgetBob: form.budgetBob,
            interests: form.interests.toList(),
            tourismType: form.tourismType,
            save: save,
          );
      state = state.copyWith(isLoading: false, result: result);
    } on ApiException catch (e) {
      state = state.copyWith(isLoading: false, errorMessage: e.message);
    }
  }
}

final generateItineraryProvider = StateNotifierProvider<GenerateItineraryNotifier, GenerateItineraryState>(
  (ref) => GenerateItineraryNotifier(ref),
);

final myItinerariesProvider = FutureProvider.autoDispose((ref) async {
  return ref.read(plannerDatasourceProvider).listMyItineraries();
});
