//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class PredictionOut {
  /// Returns a new [PredictionOut] instance.
  PredictionOut({
    required this.predictionId,
    required this.area,
    required this.kind,
    required this.text,
    required this.textKey,
    required this.windowStart,
    required this.windowEnd,
    this.ruleIds = const [],
  });

  String predictionId;

  String area;

  PredictionOutKindEnum kind;

  String text;

  String textKey;

  DateTime windowStart;

  DateTime windowEnd;

  /// Factor and rule ids behind the prediction
  List<String> ruleIds;

  @override
  bool operator ==(Object other) => identical(this, other) || other is PredictionOut &&
    other.predictionId == predictionId &&
    other.area == area &&
    other.kind == kind &&
    other.text == text &&
    other.textKey == textKey &&
    other.windowStart == windowStart &&
    other.windowEnd == windowEnd &&
    _deepEquality.equals(other.ruleIds, ruleIds);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (predictionId.hashCode) +
    (area.hashCode) +
    (kind.hashCode) +
    (text.hashCode) +
    (textKey.hashCode) +
    (windowStart.hashCode) +
    (windowEnd.hashCode) +
    (ruleIds.hashCode);

  @override
  String toString() => 'PredictionOut[predictionId=$predictionId, area=$area, kind=$kind, text=$text, textKey=$textKey, windowStart=$windowStart, windowEnd=$windowEnd, ruleIds=$ruleIds]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'prediction_id'] = this.predictionId;
      json[r'area'] = this.area;
      json[r'kind'] = this.kind;
      json[r'text'] = this.text;
      json[r'text_key'] = this.textKey;
      json[r'window_start'] = _dateFormatter.format(this.windowStart.toUtc());
      json[r'window_end'] = _dateFormatter.format(this.windowEnd.toUtc());
      json[r'rule_ids'] = this.ruleIds;
    return json;
  }

  /// Returns a new [PredictionOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static PredictionOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "PredictionOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "PredictionOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return PredictionOut(
        predictionId: mapValueOfType<String>(json, r'prediction_id')!,
        area: mapValueOfType<String>(json, r'area')!,
        kind: PredictionOutKindEnum.fromJson(json[r'kind'])!,
        text: mapValueOfType<String>(json, r'text')!,
        textKey: mapValueOfType<String>(json, r'text_key')!,
        windowStart: mapDateTime(json, r'window_start', r'')!,
        windowEnd: mapDateTime(json, r'window_end', r'')!,
        ruleIds: json[r'rule_ids'] is Iterable
            ? (json[r'rule_ids'] as Iterable).cast<String>().toList(growable: false)
            : const [],
      );
    }
    return null;
  }

  static List<PredictionOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PredictionOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PredictionOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, PredictionOut> mapFromJson(dynamic json) {
    final map = <String, PredictionOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = PredictionOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of PredictionOut-objects as value to a dart map
  static Map<String, List<PredictionOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<PredictionOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = PredictionOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'prediction_id',
    'area',
    'kind',
    'text',
    'text_key',
    'window_start',
    'window_end',
    'rule_ids',
  };
}


class PredictionOutKindEnum {
  /// Instantiate a new enum with the provided [value].
  const PredictionOutKindEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const positive = PredictionOutKindEnum._(r'positive');
  static const caution = PredictionOutKindEnum._(r'caution');

  /// List of all possible values in this [enum][PredictionOutKindEnum].
  static const values = <PredictionOutKindEnum>[
    positive,
    caution,
  ];

  static PredictionOutKindEnum? fromJson(dynamic value) => PredictionOutKindEnumTypeTransformer().decode(value);

  static List<PredictionOutKindEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PredictionOutKindEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PredictionOutKindEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [PredictionOutKindEnum] to String,
/// and [decode] dynamic data back to [PredictionOutKindEnum].
class PredictionOutKindEnumTypeTransformer {
  factory PredictionOutKindEnumTypeTransformer() => _instance ??= const PredictionOutKindEnumTypeTransformer._();

  const PredictionOutKindEnumTypeTransformer._();

  String encode(PredictionOutKindEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a PredictionOutKindEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  PredictionOutKindEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'positive': return PredictionOutKindEnum.positive;
        case r'caution': return PredictionOutKindEnum.caution;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [PredictionOutKindEnumTypeTransformer] instance.
  static PredictionOutKindEnumTypeTransformer? _instance;
}


