//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Feedback {
  /// Returns a new [Feedback] instance.
  Feedback({
    required this.outcome,
    this.comment,
    required this.predictionId,
    required this.recordedAt,
  });

  FeedbackOutcomeEnum outcome;

  String? comment;

  String predictionId;

  DateTime recordedAt;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Feedback &&
    other.outcome == outcome &&
    other.comment == comment &&
    other.predictionId == predictionId &&
    other.recordedAt == recordedAt;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (outcome.hashCode) +
    (comment == null ? 0 : comment!.hashCode) +
    (predictionId.hashCode) +
    (recordedAt.hashCode);

  @override
  String toString() => 'Feedback[outcome=$outcome, comment=$comment, predictionId=$predictionId, recordedAt=$recordedAt]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'outcome'] = this.outcome;
    if (this.comment != null) {
      json[r'comment'] = this.comment;
    } else {
      json[r'comment'] = null;
    }
      json[r'prediction_id'] = this.predictionId;
      json[r'recorded_at'] = this.recordedAt.toUtc().toIso8601String();
    return json;
  }

  /// Returns a new [Feedback] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Feedback? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Feedback[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Feedback[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Feedback(
        outcome: FeedbackOutcomeEnum.fromJson(json[r'outcome'])!,
        comment: mapValueOfType<String>(json, r'comment'),
        predictionId: mapValueOfType<String>(json, r'prediction_id')!,
        recordedAt: mapDateTime(json, r'recorded_at', r'')!,
      );
    }
    return null;
  }

  static List<Feedback> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Feedback>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Feedback.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Feedback> mapFromJson(dynamic json) {
    final map = <String, Feedback>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Feedback.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Feedback-objects as value to a dart map
  static Map<String, List<Feedback>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Feedback>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Feedback.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'outcome',
    'prediction_id',
    'recorded_at',
  };
}


class FeedbackOutcomeEnum {
  /// Instantiate a new enum with the provided [value].
  const FeedbackOutcomeEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const happened = FeedbackOutcomeEnum._(r'happened');
  static const partly = FeedbackOutcomeEnum._(r'partly');
  static const didNotHappen = FeedbackOutcomeEnum._(r'did_not_happen');
  static const notSure = FeedbackOutcomeEnum._(r'not_sure');

  /// List of all possible values in this [enum][FeedbackOutcomeEnum].
  static const values = <FeedbackOutcomeEnum>[
    happened,
    partly,
    didNotHappen,
    notSure,
  ];

  static FeedbackOutcomeEnum? fromJson(dynamic value) => FeedbackOutcomeEnumTypeTransformer().decode(value);

  static List<FeedbackOutcomeEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <FeedbackOutcomeEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = FeedbackOutcomeEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [FeedbackOutcomeEnum] to String,
/// and [decode] dynamic data back to [FeedbackOutcomeEnum].
class FeedbackOutcomeEnumTypeTransformer {
  factory FeedbackOutcomeEnumTypeTransformer() => _instance ??= const FeedbackOutcomeEnumTypeTransformer._();

  const FeedbackOutcomeEnumTypeTransformer._();

  String encode(FeedbackOutcomeEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a FeedbackOutcomeEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  FeedbackOutcomeEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'happened': return FeedbackOutcomeEnum.happened;
        case r'partly': return FeedbackOutcomeEnum.partly;
        case r'did_not_happen': return FeedbackOutcomeEnum.didNotHappen;
        case r'not_sure': return FeedbackOutcomeEnum.notSure;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [FeedbackOutcomeEnumTypeTransformer] instance.
  static FeedbackOutcomeEnumTypeTransformer? _instance;
}


