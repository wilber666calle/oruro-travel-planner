class PlaceModel {
  final int id;
  final String name;
  final String description;
  final double latitude;
  final double longitude;
  final String address;
  final List<int> categoryIds;
  final int averageVisitMinutes;
  final double priceBob;
  final String? openingTime;
  final String? closingTime;
  final double ratingAvg;
  final int ratingCount;
  final String? imageUrl;
  final bool isDemoData;

  PlaceModel({
    required this.id,
    required this.name,
    required this.description,
    required this.latitude,
    required this.longitude,
    required this.address,
    required this.categoryIds,
    required this.averageVisitMinutes,
    required this.priceBob,
    required this.ratingAvg,
    required this.ratingCount,
    this.openingTime,
    this.closingTime,
    this.imageUrl,
    this.isDemoData = true,
  });

  factory PlaceModel.fromJson(Map<String, dynamic> json) => PlaceModel(
        id: json["id"] as int,
        name: json["name"] as String,
        description: json["description"] as String? ?? "",
        latitude: (json["latitude"] as num).toDouble(),
        longitude: (json["longitude"] as num).toDouble(),
        address: json["address"] as String? ?? "",
        categoryIds: (json["category_ids"] as List?)?.map((e) => e as int).toList() ?? [],
        averageVisitMinutes: json["average_visit_minutes"] as int? ?? 60,
        priceBob: (json["price_bob"] as num?)?.toDouble() ?? 0,
        openingTime: json["opening_time"] as String?,
        closingTime: json["closing_time"] as String?,
        ratingAvg: (json["rating_avg"] as num?)?.toDouble() ?? 0,
        ratingCount: json["rating_count"] as int? ?? 0,
        imageUrl: json["image_url"] as String?,
        isDemoData: json["is_demo_data"] as bool? ?? true,
      );
}
