//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ActivationWindow {
  /// Returns a new [ActivationWindow] instance.
  ActivationWindow({
    required this.level,
    this.path = const [],
    required this.start,
    required this.end,
  });

  ActivationWindowLevelEnum level;

  /// Dasha lords from Maha down, e.g. ['jupiter', 'venus']
  List<String> path;

  DateTime start;

  DateTime end;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ActivationWindow &&
    other.level == level &&
    _deepEquality.equals(other.path, path) &&
    other.start == start &&
    other.end == end;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (level.hashCode) +
    (path.hashCode) +
    (start.hashCode) +
    (end.hashCode);

  @override
  String toString() => 'ActivationWindow[level=$level, path=$path, start=$start, end=$end]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'level'] = this.level;
      json[r'path'] = this.path;
      json[r'start'] = this.start.toUtc().toIso8601String();
      json[r'end'] = this.end.toUtc().toIso8601String();
    return json;
  }

  /// Returns a new [ActivationWindow] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ActivationWindow? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ActivationWindow[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ActivationWindow[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ActivationWindow(
        level: ActivationWindowLevelEnum.fromJson(json[r'level'])!,
        path: json[r'path'] is Iterable
            ? (json[r'path'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        start: mapDateTime(json, r'start', r'')!,
        end: mapDateTime(json, r'end', r'')!,
      );
    }
    return null;
  }

  static List<ActivationWindow> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ActivationWindow>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ActivationWindow.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ActivationWindow> mapFromJson(dynamic json) {
    final map = <String, ActivationWindow>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ActivationWindow.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ActivationWindow-objects as value to a dart map
  static Map<String, List<ActivationWindow>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ActivationWindow>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ActivationWindow.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'level',
    'path',
    'start',
    'end',
  };
}


class ActivationWindowLevelEnum {
  /// Instantiate a new enum with the provided [value].
  const ActivationWindowLevelEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const maha = ActivationWindowLevelEnum._(r'maha');
  static const antar = ActivationWindowLevelEnum._(r'antar');

  /// List of all possible values in this [enum][ActivationWindowLevelEnum].
  static const values = <ActivationWindowLevelEnum>[
    maha,
    antar,
  ];

  static ActivationWindowLevelEnum? fromJson(dynamic value) => ActivationWindowLevelEnumTypeTransformer().decode(value);

  static List<ActivationWindowLevelEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ActivationWindowLevelEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ActivationWindowLevelEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ActivationWindowLevelEnum] to String,
/// and [decode] dynamic data back to [ActivationWindowLevelEnum].
class ActivationWindowLevelEnumTypeTransformer {
  factory ActivationWindowLevelEnumTypeTransformer() => _instance ??= const ActivationWindowLevelEnumTypeTransformer._();

  const ActivationWindowLevelEnumTypeTransformer._();

  String encode(ActivationWindowLevelEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ActivationWindowLevelEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ActivationWindowLevelEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'maha': return ActivationWindowLevelEnum.maha;
        case r'antar': return ActivationWindowLevelEnum.antar;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ActivationWindowLevelEnumTypeTransformer] instance.
  static ActivationWindowLevelEnumTypeTransformer? _instance;
}


