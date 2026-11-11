//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class LocalizedDosha {
  /// Returns a new [LocalizedDosha] instance.
  LocalizedDosha({
    required this.ruleId,
    required this.nameKey,
    required this.present,
    required this.cancelled,
    this.severity,
    this.cancellationKeys = const [],
    this.remedyKeys = const [],
    required this.name,
    required this.statusText,
    this.cancellationTexts = const [],
  });

  String ruleId;

  String nameKey;

  bool present;

  bool cancelled;

  LocalizedDoshaSeverityEnum? severity;

  List<String> cancellationKeys;

  List<String> remedyKeys;

  String name;

  String statusText;

  List<String> cancellationTexts;

  @override
  bool operator ==(Object other) => identical(this, other) || other is LocalizedDosha &&
    other.ruleId == ruleId &&
    other.nameKey == nameKey &&
    other.present == present &&
    other.cancelled == cancelled &&
    other.severity == severity &&
    _deepEquality.equals(other.cancellationKeys, cancellationKeys) &&
    _deepEquality.equals(other.remedyKeys, remedyKeys) &&
    other.name == name &&
    other.statusText == statusText &&
    _deepEquality.equals(other.cancellationTexts, cancellationTexts);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (ruleId.hashCode) +
    (nameKey.hashCode) +
    (present.hashCode) +
    (cancelled.hashCode) +
    (severity == null ? 0 : severity!.hashCode) +
    (cancellationKeys.hashCode) +
    (remedyKeys.hashCode) +
    (name.hashCode) +
    (statusText.hashCode) +
    (cancellationTexts.hashCode);

  @override
  String toString() => 'LocalizedDosha[ruleId=$ruleId, nameKey=$nameKey, present=$present, cancelled=$cancelled, severity=$severity, cancellationKeys=$cancellationKeys, remedyKeys=$remedyKeys, name=$name, statusText=$statusText, cancellationTexts=$cancellationTexts]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'rule_id'] = this.ruleId;
      json[r'name_key'] = this.nameKey;
      json[r'present'] = this.present;
      json[r'cancelled'] = this.cancelled;
    if (this.severity != null) {
      json[r'severity'] = this.severity;
    } else {
      json[r'severity'] = null;
    }
      json[r'cancellation_keys'] = this.cancellationKeys;
      json[r'remedy_keys'] = this.remedyKeys;
      json[r'name'] = this.name;
      json[r'status_text'] = this.statusText;
      json[r'cancellation_texts'] = this.cancellationTexts;
    return json;
  }

  /// Returns a new [LocalizedDosha] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static LocalizedDosha? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "LocalizedDosha[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "LocalizedDosha[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return LocalizedDosha(
        ruleId: mapValueOfType<String>(json, r'rule_id')!,
        nameKey: mapValueOfType<String>(json, r'name_key')!,
        present: mapValueOfType<bool>(json, r'present')!,
        cancelled: mapValueOfType<bool>(json, r'cancelled')!,
        severity: LocalizedDoshaSeverityEnum.fromJson(json[r'severity']),
        cancellationKeys: json[r'cancellation_keys'] is Iterable
            ? (json[r'cancellation_keys'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        remedyKeys: json[r'remedy_keys'] is Iterable
            ? (json[r'remedy_keys'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        name: mapValueOfType<String>(json, r'name')!,
        statusText: mapValueOfType<String>(json, r'status_text')!,
        cancellationTexts: json[r'cancellation_texts'] is Iterable
            ? (json[r'cancellation_texts'] as Iterable).cast<String>().toList(growable: false)
            : const [],
      );
    }
    return null;
  }

  static List<LocalizedDosha> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LocalizedDosha>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LocalizedDosha.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, LocalizedDosha> mapFromJson(dynamic json) {
    final map = <String, LocalizedDosha>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = LocalizedDosha.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of LocalizedDosha-objects as value to a dart map
  static Map<String, List<LocalizedDosha>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<LocalizedDosha>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = LocalizedDosha.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'rule_id',
    'name_key',
    'present',
    'cancelled',
    'cancellation_keys',
    'remedy_keys',
    'name',
    'status_text',
    'cancellation_texts',
  };
}


class LocalizedDoshaSeverityEnum {
  /// Instantiate a new enum with the provided [value].
  const LocalizedDoshaSeverityEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const mild = LocalizedDoshaSeverityEnum._(r'mild');
  static const strong = LocalizedDoshaSeverityEnum._(r'strong');

  /// List of all possible values in this [enum][LocalizedDoshaSeverityEnum].
  static const values = <LocalizedDoshaSeverityEnum>[
    mild,
    strong,
  ];

  static LocalizedDoshaSeverityEnum? fromJson(dynamic value) => LocalizedDoshaSeverityEnumTypeTransformer().decode(value);

  static List<LocalizedDoshaSeverityEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LocalizedDoshaSeverityEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LocalizedDoshaSeverityEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [LocalizedDoshaSeverityEnum] to String,
/// and [decode] dynamic data back to [LocalizedDoshaSeverityEnum].
class LocalizedDoshaSeverityEnumTypeTransformer {
  factory LocalizedDoshaSeverityEnumTypeTransformer() => _instance ??= const LocalizedDoshaSeverityEnumTypeTransformer._();

  const LocalizedDoshaSeverityEnumTypeTransformer._();

  String encode(LocalizedDoshaSeverityEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a LocalizedDoshaSeverityEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  LocalizedDoshaSeverityEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'mild': return LocalizedDoshaSeverityEnum.mild;
        case r'strong': return LocalizedDoshaSeverityEnum.strong;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [LocalizedDoshaSeverityEnumTypeTransformer] instance.
  static LocalizedDoshaSeverityEnumTypeTransformer? _instance;
}


