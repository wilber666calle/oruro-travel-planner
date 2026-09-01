class ItineraryItemModel {
  final int? id;
  final int? placeId;
  final int dayNumber;
  final String startTime;
  final String endTime;
  final int orderIndex;
  final String? notes;

  ItineraryItemModel({
    this.id,
    this.placeId,
    required this.dayNumber,
    required this.startTime,
    required this.endTime,
    required this.orderIndex,
    this.notes,
  });

  factory ItineraryItemModel.fromJson(Map<String, dynamic> json) => ItineraryItemModel(
        id: json["id"] as int?,
        placeId: json["place_id"] as int?,
        dayNumber: json["day_number"] as int,
        startTime: json["start_time"] as String,
        endTime: json["end_time"] as String,
        orderIndex: json["order_index"] as int? ?? 0,
        notes: json["notes"] as String?,
      );
}

class ItineraryModel {
  final int? id;
  final String title;
  final String startDate;
  final int days;
  final double budgetBob;
  final List<String> interests;
  final String? tourismType;
  final List<ItineraryItemModel> items;

  ItineraryModel({
    this.id,
    required this.title,
    required this.startDate,
    required this.days,
    required this.budgetBob,
    required this.interests,
    required this.items,
    this.tourismType,
  });

  factory ItineraryModel.fromJson(Map<String, dynamic> json) => ItineraryModel(
        id: json["id"] as int?,
        title: json["title"] as String,
        startDate: json["start_date"] as String,
        days: json["days"] as int,
        budgetBob: (json["budget_bob"] as num).toDouble(),
        interests: (json["interests"] as List?)?.map((e) => e.toString()).toList() ?? [],
        tourismType: json["tourism_type"] as String?,
        items: (json["items"] as List? ?? [])
            .map((e) => ItineraryItemModel.fromJson(e as Map<String, dynamic>))
            .toList(),
      );

  Map<int, List<ItineraryItemModel>> get itemsByDay {
    final Map<int, List<ItineraryItemModel>> grouped = {};
    for (final item in items) {
      grouped.putIfAbsent(item.dayNumber, () => []).add(item);
    }
    return grouped;
  }
}
