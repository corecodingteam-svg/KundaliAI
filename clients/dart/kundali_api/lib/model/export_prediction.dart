//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ExportPrediction {
  /// Returns a new [ExportPrediction] instance.
  ExportPrediction({
    required this.predictionId,
    required this.profileId,
    required this.source_,
    required this.area,
    required this.windowStart,
    required this.windowEnd,
    required this.createdAt,
  });

  String predictionId;

  String profileId;

  ExportPredictionSource_Enum source_;

  String area;

  DateTime windowStart;

  DateTime windowEnd;

  DateTime createdAt;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ExportPrediction &&
    other.predictionId == predictionId &&
    other.profileId == profileId &&
    other.source_ == source_ &&
    other.area == area &&
    other.windowStart == windowStart &&
    other.windowEnd == windowEnd &&
    other.createdAt == createdAt;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (predictionId.hashCode) +
    (profileId.hashCode) +
    (source_.hashCode) +
    (area.hashCode) +
    (windowStart.hashCode) +
    (windowEnd.hashCode) +
    (createdAt.hashCode);

  @override
  String toString() => 'ExportPrediction[predictionId=$predictionId, profileId=$profileId, source_=$source_, area=$area, windowStart=$windowStart, windowEnd=$windowEnd, createdAt=$createdAt]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'prediction_id'] = this.predictionId;
      json[r'profile_id'] = this.profileId;
      json[r'source'] = this.source_;
      json[r'area'] = this.area;
      json[r'window_start'] = _dateFormatter.format(this.windowStart.toUtc());
      json[r'window_end'] = _dateFormatter.format(this.windowEnd.toUtc());
      json[r'created_at'] = this.createdAt.toUtc().toIso8601String();
    return json;
  }

  /// Returns a new [ExportPrediction] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ExportPrediction? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ExportPrediction[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ExportPrediction[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ExportPrediction(
        predictionId: mapValueOfType<String>(json, r'prediction_id')!,
        profileId: mapValueOfType<String>(json, r'profile_id')!,
        source_: ExportPredictionSource_Enum.fromJson(json[r'source'])!,
        area: mapValueOfType<String>(json, r'area')!,
        windowStart: mapDateTime(json, r'window_start', r'')!,
        windowEnd: mapDateTime(json, r'window_end', r'')!,
        createdAt: mapDateTime(json, r'created_at', r'')!,
      );
    }
    return null;
  }

  static List<ExportPrediction> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ExportPrediction>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ExportPrediction.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ExportPrediction> mapFromJson(dynamic json) {
    final map = <String, ExportPrediction>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ExportPrediction.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ExportPrediction-objects as value to a dart map
  static Map<String, List<ExportPrediction>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ExportPrediction>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ExportPrediction.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'prediction_id',
    'profile_id',
    'source',
    'area',
    'window_start',
    'window_end',
    'created_at',
  };
}


class ExportPredictionSource_Enum {
  /// Instantiate a new enum with the provided [value].
  const ExportPredictionSource_Enum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const horoscope = ExportPredictionSource_Enum._(r'horoscope');
  static const question = ExportPredictionSource_Enum._(r'question');

  /// List of all possible values in this [enum][ExportPredictionSource_Enum].
  static const values = <ExportPredictionSource_Enum>[
    horoscope,
    question,
  ];

  static ExportPredictionSource_Enum? fromJson(dynamic value) => ExportPredictionSource_EnumTypeTransformer().decode(value);

  static List<ExportPredictionSource_Enum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ExportPredictionSource_Enum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ExportPredictionSource_Enum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ExportPredictionSource_Enum] to String,
/// and [decode] dynamic data back to [ExportPredictionSource_Enum].
class ExportPredictionSource_EnumTypeTransformer {
  factory ExportPredictionSource_EnumTypeTransformer() => _instance ??= const ExportPredictionSource_EnumTypeTransformer._();

  const ExportPredictionSource_EnumTypeTransformer._();

  String encode(ExportPredictionSource_Enum data) => data.value;

  /// Decodes a [dynamic value][data] to a ExportPredictionSource_Enum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ExportPredictionSource_Enum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'horoscope': return ExportPredictionSource_Enum.horoscope;
        case r'question': return ExportPredictionSource_Enum.question;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ExportPredictionSource_EnumTypeTransformer] instance.
  static ExportPredictionSource_EnumTypeTransformer? _instance;
}


