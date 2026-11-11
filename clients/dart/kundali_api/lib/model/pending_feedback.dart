//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class PendingFeedback {
  /// Returns a new [PendingFeedback] instance.
  PendingFeedback({
    required this.predictionId,
    required this.profileId,
    required this.area,
    this.kind,
    required this.text,
    required this.windowStart,
    required this.windowEnd,
  });

  String predictionId;

  String profileId;

  /// Life area key
  String area;

  PendingFeedbackKindEnum? kind;

  /// Check-in question in the response language
  String text;

  DateTime windowStart;

  DateTime windowEnd;

  @override
  bool operator ==(Object other) => identical(this, other) || other is PendingFeedback &&
    other.predictionId == predictionId &&
    other.profileId == profileId &&
    other.area == area &&
    other.kind == kind &&
    other.text == text &&
    other.windowStart == windowStart &&
    other.windowEnd == windowEnd;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (predictionId.hashCode) +
    (profileId.hashCode) +
    (area.hashCode) +
    (kind == null ? 0 : kind!.hashCode) +
    (text.hashCode) +
    (windowStart.hashCode) +
    (windowEnd.hashCode);

  @override
  String toString() => 'PendingFeedback[predictionId=$predictionId, profileId=$profileId, area=$area, kind=$kind, text=$text, windowStart=$windowStart, windowEnd=$windowEnd]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'prediction_id'] = this.predictionId;
      json[r'profile_id'] = this.profileId;
      json[r'area'] = this.area;
    if (this.kind != null) {
      json[r'kind'] = this.kind;
    } else {
      json[r'kind'] = null;
    }
      json[r'text'] = this.text;
      json[r'window_start'] = _dateFormatter.format(this.windowStart.toUtc());
      json[r'window_end'] = _dateFormatter.format(this.windowEnd.toUtc());
    return json;
  }

  /// Returns a new [PendingFeedback] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static PendingFeedback? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "PendingFeedback[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "PendingFeedback[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return PendingFeedback(
        predictionId: mapValueOfType<String>(json, r'prediction_id')!,
        profileId: mapValueOfType<String>(json, r'profile_id')!,
        area: mapValueOfType<String>(json, r'area')!,
        kind: PendingFeedbackKindEnum.fromJson(json[r'kind']),
        text: mapValueOfType<String>(json, r'text')!,
        windowStart: mapDateTime(json, r'window_start', r'')!,
        windowEnd: mapDateTime(json, r'window_end', r'')!,
      );
    }
    return null;
  }

  static List<PendingFeedback> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PendingFeedback>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PendingFeedback.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, PendingFeedback> mapFromJson(dynamic json) {
    final map = <String, PendingFeedback>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = PendingFeedback.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of PendingFeedback-objects as value to a dart map
  static Map<String, List<PendingFeedback>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<PendingFeedback>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = PendingFeedback.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'prediction_id',
    'profile_id',
    'area',
    'text',
    'window_start',
    'window_end',
  };
}


class PendingFeedbackKindEnum {
  /// Instantiate a new enum with the provided [value].
  const PendingFeedbackKindEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const positive = PendingFeedbackKindEnum._(r'positive');
  static const caution = PendingFeedbackKindEnum._(r'caution');

  /// List of all possible values in this [enum][PendingFeedbackKindEnum].
  static const values = <PendingFeedbackKindEnum>[
    positive,
    caution,
  ];

  static PendingFeedbackKindEnum? fromJson(dynamic value) => PendingFeedbackKindEnumTypeTransformer().decode(value);

  static List<PendingFeedbackKindEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PendingFeedbackKindEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PendingFeedbackKindEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [PendingFeedbackKindEnum] to String,
/// and [decode] dynamic data back to [PendingFeedbackKindEnum].
class PendingFeedbackKindEnumTypeTransformer {
  factory PendingFeedbackKindEnumTypeTransformer() => _instance ??= const PendingFeedbackKindEnumTypeTransformer._();

  const PendingFeedbackKindEnumTypeTransformer._();

  String encode(PendingFeedbackKindEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a PendingFeedbackKindEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  PendingFeedbackKindEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'positive': return PendingFeedbackKindEnum.positive;
        case r'caution': return PendingFeedbackKindEnum.caution;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [PendingFeedbackKindEnumTypeTransformer] instance.
  static PendingFeedbackKindEnumTypeTransformer? _instance;
}


