//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ManglikResult {
  /// Returns a new [ManglikResult] instance.
  ManglikResult({
    required this.manglik,
    required this.present,
    required this.severity,
    required this.statusKey,
    this.fromReferences = const [],
    this.marsHouses = const {},
    required this.cancelled,
    this.cancellationKeys = const [],
  });

  /// Present and not cancelled
  bool manglik;

  /// Mars in a Manglik house from at least one reference
  bool present;

  /// none: not present; mild: from one reference; strong: from two or three (before cancellations)
  ManglikResultSeverityEnum severity;

  /// Calm i18n wording key, e.g. manglik.status.mild
  String statusKey;

  List<String> fromReferences;

  /// Mars's house from each reference
  Map<String, int> marsHouses;

  bool cancelled;

  List<String> cancellationKeys;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ManglikResult &&
    other.manglik == manglik &&
    other.present == present &&
    other.severity == severity &&
    other.statusKey == statusKey &&
    _deepEquality.equals(other.fromReferences, fromReferences) &&
    _deepEquality.equals(other.marsHouses, marsHouses) &&
    other.cancelled == cancelled &&
    _deepEquality.equals(other.cancellationKeys, cancellationKeys);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (manglik.hashCode) +
    (present.hashCode) +
    (severity.hashCode) +
    (statusKey.hashCode) +
    (fromReferences.hashCode) +
    (marsHouses.hashCode) +
    (cancelled.hashCode) +
    (cancellationKeys.hashCode);

  @override
  String toString() => 'ManglikResult[manglik=$manglik, present=$present, severity=$severity, statusKey=$statusKey, fromReferences=$fromReferences, marsHouses=$marsHouses, cancelled=$cancelled, cancellationKeys=$cancellationKeys]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'manglik'] = this.manglik;
      json[r'present'] = this.present;
      json[r'severity'] = this.severity;
      json[r'status_key'] = this.statusKey;
      json[r'from_references'] = this.fromReferences;
      json[r'mars_houses'] = this.marsHouses;
      json[r'cancelled'] = this.cancelled;
      json[r'cancellation_keys'] = this.cancellationKeys;
    return json;
  }

  /// Returns a new [ManglikResult] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ManglikResult? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ManglikResult[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ManglikResult[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ManglikResult(
        manglik: mapValueOfType<bool>(json, r'manglik')!,
        present: mapValueOfType<bool>(json, r'present')!,
        severity: ManglikResultSeverityEnum.fromJson(json[r'severity'])!,
        statusKey: mapValueOfType<String>(json, r'status_key')!,
        fromReferences: json[r'from_references'] is Iterable
            ? (json[r'from_references'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        marsHouses: mapCastOfType<String, int>(json, r'mars_houses')!,
        cancelled: mapValueOfType<bool>(json, r'cancelled')!,
        cancellationKeys: json[r'cancellation_keys'] is Iterable
            ? (json[r'cancellation_keys'] as Iterable).cast<String>().toList(growable: false)
            : const [],
      );
    }
    return null;
  }

  static List<ManglikResult> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ManglikResult>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ManglikResult.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ManglikResult> mapFromJson(dynamic json) {
    final map = <String, ManglikResult>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ManglikResult.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ManglikResult-objects as value to a dart map
  static Map<String, List<ManglikResult>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ManglikResult>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ManglikResult.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'manglik',
    'present',
    'severity',
    'status_key',
    'from_references',
    'mars_houses',
    'cancelled',
    'cancellation_keys',
  };
}

/// none: not present; mild: from one reference; strong: from two or three (before cancellations)
class ManglikResultSeverityEnum {
  /// Instantiate a new enum with the provided [value].
  const ManglikResultSeverityEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const none = ManglikResultSeverityEnum._(r'none');
  static const mild = ManglikResultSeverityEnum._(r'mild');
  static const strong = ManglikResultSeverityEnum._(r'strong');

  /// List of all possible values in this [enum][ManglikResultSeverityEnum].
  static const values = <ManglikResultSeverityEnum>[
    none,
    mild,
    strong,
  ];

  static ManglikResultSeverityEnum? fromJson(dynamic value) => ManglikResultSeverityEnumTypeTransformer().decode(value);

  static List<ManglikResultSeverityEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ManglikResultSeverityEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ManglikResultSeverityEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ManglikResultSeverityEnum] to String,
/// and [decode] dynamic data back to [ManglikResultSeverityEnum].
class ManglikResultSeverityEnumTypeTransformer {
  factory ManglikResultSeverityEnumTypeTransformer() => _instance ??= const ManglikResultSeverityEnumTypeTransformer._();

  const ManglikResultSeverityEnumTypeTransformer._();

  String encode(ManglikResultSeverityEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ManglikResultSeverityEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ManglikResultSeverityEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'none': return ManglikResultSeverityEnum.none;
        case r'mild': return ManglikResultSeverityEnum.mild;
        case r'strong': return ManglikResultSeverityEnum.strong;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ManglikResultSeverityEnumTypeTransformer] instance.
  static ManglikResultSeverityEnumTypeTransformer? _instance;
}


