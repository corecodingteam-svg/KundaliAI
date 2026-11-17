//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class WindowOut {
  /// Returns a new [WindowOut] instance.
  WindowOut({
    required this.rank,
    required this.start,
    required this.end,
    required this.startMonth,
    required this.endMonth,
    required this.period,
    required this.score,
    required this.confidence,
    required this.confidenceLabel,
    this.closeToBest = false,
    this.reasons = const [],
    required this.predictionId,
  });

  /// Minimum value: 1
  int rank;

  /// First day of the first month
  DateTime start;

  /// Last day of the last month
  DateTime end;

  String startMonth;

  String endMonth;

  /// Month range in the response language
  String period;

  /// Relative score (50 = a typical month)
  ///
  /// Minimum value: 0
  /// Maximum value: 100
  int score;

  WindowOutConfidenceEnum confidence;

  String confidenceLabel;

  /// Scores within the tie margin of window #1: the order is not meaningful
  bool closeToBest;

  List<ReasonOut> reasons;

  String predictionId;

  @override
  bool operator ==(Object other) => identical(this, other) || other is WindowOut &&
    other.rank == rank &&
    other.start == start &&
    other.end == end &&
    other.startMonth == startMonth &&
    other.endMonth == endMonth &&
    other.period == period &&
    other.score == score &&
    other.confidence == confidence &&
    other.confidenceLabel == confidenceLabel &&
    other.closeToBest == closeToBest &&
    _deepEquality.equals(other.reasons, reasons) &&
    other.predictionId == predictionId;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (rank.hashCode) +
    (start.hashCode) +
    (end.hashCode) +
    (startMonth.hashCode) +
    (endMonth.hashCode) +
    (period.hashCode) +
    (score.hashCode) +
    (confidence.hashCode) +
    (confidenceLabel.hashCode) +
    (closeToBest.hashCode) +
    (reasons.hashCode) +
    (predictionId.hashCode);

  @override
  String toString() => 'WindowOut[rank=$rank, start=$start, end=$end, startMonth=$startMonth, endMonth=$endMonth, period=$period, score=$score, confidence=$confidence, confidenceLabel=$confidenceLabel, closeToBest=$closeToBest, reasons=$reasons, predictionId=$predictionId]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'rank'] = this.rank;
      json[r'start'] = _dateFormatter.format(this.start.toUtc());
      json[r'end'] = _dateFormatter.format(this.end.toUtc());
      json[r'start_month'] = this.startMonth;
      json[r'end_month'] = this.endMonth;
      json[r'period'] = this.period;
      json[r'score'] = this.score;
      json[r'confidence'] = this.confidence;
      json[r'confidence_label'] = this.confidenceLabel;
      json[r'close_to_best'] = this.closeToBest;
      json[r'reasons'] = this.reasons;
      json[r'prediction_id'] = this.predictionId;
    return json;
  }

  /// Returns a new [WindowOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static WindowOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "WindowOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "WindowOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return WindowOut(
        rank: mapValueOfType<int>(json, r'rank')!,
        start: mapDateTime(json, r'start', r'')!,
        end: mapDateTime(json, r'end', r'')!,
        startMonth: mapValueOfType<String>(json, r'start_month')!,
        endMonth: mapValueOfType<String>(json, r'end_month')!,
        period: mapValueOfType<String>(json, r'period')!,
        score: mapValueOfType<int>(json, r'score')!,
        confidence: WindowOutConfidenceEnum.fromJson(json[r'confidence'])!,
        confidenceLabel: mapValueOfType<String>(json, r'confidence_label')!,
        closeToBest: mapValueOfType<bool>(json, r'close_to_best') ?? false,
        reasons: ReasonOut.listFromJson(json[r'reasons']),
        predictionId: mapValueOfType<String>(json, r'prediction_id')!,
      );
    }
    return null;
  }

  static List<WindowOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <WindowOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = WindowOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, WindowOut> mapFromJson(dynamic json) {
    final map = <String, WindowOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = WindowOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of WindowOut-objects as value to a dart map
  static Map<String, List<WindowOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<WindowOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = WindowOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'rank',
    'start',
    'end',
    'start_month',
    'end_month',
    'period',
    'score',
    'confidence',
    'confidence_label',
    'reasons',
    'prediction_id',
  };
}


class WindowOutConfidenceEnum {
  /// Instantiate a new enum with the provided [value].
  const WindowOutConfidenceEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const strong = WindowOutConfidenceEnum._(r'strong');
  static const moderate = WindowOutConfidenceEnum._(r'moderate');
  static const weak = WindowOutConfidenceEnum._(r'weak');

  /// List of all possible values in this [enum][WindowOutConfidenceEnum].
  static const values = <WindowOutConfidenceEnum>[
    strong,
    moderate,
    weak,
  ];

  static WindowOutConfidenceEnum? fromJson(dynamic value) => WindowOutConfidenceEnumTypeTransformer().decode(value);

  static List<WindowOutConfidenceEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <WindowOutConfidenceEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = WindowOutConfidenceEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [WindowOutConfidenceEnum] to String,
/// and [decode] dynamic data back to [WindowOutConfidenceEnum].
class WindowOutConfidenceEnumTypeTransformer {
  factory WindowOutConfidenceEnumTypeTransformer() => _instance ??= const WindowOutConfidenceEnumTypeTransformer._();

  const WindowOutConfidenceEnumTypeTransformer._();

  String encode(WindowOutConfidenceEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a WindowOutConfidenceEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  WindowOutConfidenceEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'strong': return WindowOutConfidenceEnum.strong;
        case r'moderate': return WindowOutConfidenceEnum.moderate;
        case r'weak': return WindowOutConfidenceEnum.weak;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [WindowOutConfidenceEnumTypeTransformer] instance.
  static WindowOutConfidenceEnumTypeTransformer? _instance;
}


