//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class FeedbackIn {
  /// Returns a new [FeedbackIn] instance.
  FeedbackIn({
    required this.outcome,
    this.comment,
  });

  FeedbackInOutcomeEnum outcome;

  String? comment;

  @override
  bool operator ==(Object other) => identical(this, other) || other is FeedbackIn &&
    other.outcome == outcome &&
    other.comment == comment;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (outcome.hashCode) +
    (comment == null ? 0 : comment!.hashCode);

  @override
  String toString() => 'FeedbackIn[outcome=$outcome, comment=$comment]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'outcome'] = this.outcome;
    if (this.comment != null) {
      json[r'comment'] = this.comment;
    } else {
      json[r'comment'] = null;
    }
    return json;
  }

  /// Returns a new [FeedbackIn] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static FeedbackIn? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "FeedbackIn[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "FeedbackIn[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return FeedbackIn(
        outcome: FeedbackInOutcomeEnum.fromJson(json[r'outcome'])!,
        comment: mapValueOfType<String>(json, r'comment'),
      );
    }
    return null;
  }

  static List<FeedbackIn> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <FeedbackIn>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = FeedbackIn.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, FeedbackIn> mapFromJson(dynamic json) {
    final map = <String, FeedbackIn>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = FeedbackIn.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of FeedbackIn-objects as value to a dart map
  static Map<String, List<FeedbackIn>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<FeedbackIn>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = FeedbackIn.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'outcome',
  };
}


class FeedbackInOutcomeEnum {
  /// Instantiate a new enum with the provided [value].
  const FeedbackInOutcomeEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const happened = FeedbackInOutcomeEnum._(r'happened');
  static const partly = FeedbackInOutcomeEnum._(r'partly');
  static const didNotHappen = FeedbackInOutcomeEnum._(r'did_not_happen');
  static const notSure = FeedbackInOutcomeEnum._(r'not_sure');

  /// List of all possible values in this [enum][FeedbackInOutcomeEnum].
  static const values = <FeedbackInOutcomeEnum>[
    happened,
    partly,
    didNotHappen,
    notSure,
  ];

  static FeedbackInOutcomeEnum? fromJson(dynamic value) => FeedbackInOutcomeEnumTypeTransformer().decode(value);

  static List<FeedbackInOutcomeEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <FeedbackInOutcomeEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = FeedbackInOutcomeEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [FeedbackInOutcomeEnum] to String,
/// and [decode] dynamic data back to [FeedbackInOutcomeEnum].
class FeedbackInOutcomeEnumTypeTransformer {
  factory FeedbackInOutcomeEnumTypeTransformer() => _instance ??= const FeedbackInOutcomeEnumTypeTransformer._();

  const FeedbackInOutcomeEnumTypeTransformer._();

  String encode(FeedbackInOutcomeEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a FeedbackInOutcomeEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  FeedbackInOutcomeEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'happened': return FeedbackInOutcomeEnum.happened;
        case r'partly': return FeedbackInOutcomeEnum.partly;
        case r'did_not_happen': return FeedbackInOutcomeEnum.didNotHappen;
        case r'not_sure': return FeedbackInOutcomeEnum.notSure;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [FeedbackInOutcomeEnumTypeTransformer] instance.
  static FeedbackInOutcomeEnumTypeTransformer? _instance;
}


