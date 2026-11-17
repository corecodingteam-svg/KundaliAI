//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class DhaiyaOut {
  /// Returns a new [DhaiyaOut] instance.
  DhaiyaOut({
    required this.kind,
    required this.name,
    required this.start,
    required this.end,
    required this.ageStart,
    required this.current,
  });

  DhaiyaOutKindEnum kind;

  String name;

  DateTime start;

  DateTime end;

  num ageStart;

  bool current;

  @override
  bool operator ==(Object other) => identical(this, other) || other is DhaiyaOut &&
    other.kind == kind &&
    other.name == name &&
    other.start == start &&
    other.end == end &&
    other.ageStart == ageStart &&
    other.current == current;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (kind.hashCode) +
    (name.hashCode) +
    (start.hashCode) +
    (end.hashCode) +
    (ageStart.hashCode) +
    (current.hashCode);

  @override
  String toString() => 'DhaiyaOut[kind=$kind, name=$name, start=$start, end=$end, ageStart=$ageStart, current=$current]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'kind'] = this.kind;
      json[r'name'] = this.name;
      json[r'start'] = _dateFormatter.format(this.start.toUtc());
      json[r'end'] = _dateFormatter.format(this.end.toUtc());
      json[r'age_start'] = this.ageStart;
      json[r'current'] = this.current;
    return json;
  }

  /// Returns a new [DhaiyaOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static DhaiyaOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "DhaiyaOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "DhaiyaOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return DhaiyaOut(
        kind: DhaiyaOutKindEnum.fromJson(json[r'kind'])!,
        name: mapValueOfType<String>(json, r'name')!,
        start: mapDateTime(json, r'start', r'')!,
        end: mapDateTime(json, r'end', r'')!,
        ageStart: num.parse('${json[r'age_start']}'),
        current: mapValueOfType<bool>(json, r'current')!,
      );
    }
    return null;
  }

  static List<DhaiyaOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DhaiyaOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DhaiyaOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, DhaiyaOut> mapFromJson(dynamic json) {
    final map = <String, DhaiyaOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = DhaiyaOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of DhaiyaOut-objects as value to a dart map
  static Map<String, List<DhaiyaOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<DhaiyaOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = DhaiyaOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'kind',
    'name',
    'start',
    'end',
    'age_start',
    'current',
  };
}


class DhaiyaOutKindEnum {
  /// Instantiate a new enum with the provided [value].
  const DhaiyaOutKindEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const kantaka = DhaiyaOutKindEnum._(r'kantaka');
  static const ashtama = DhaiyaOutKindEnum._(r'ashtama');

  /// List of all possible values in this [enum][DhaiyaOutKindEnum].
  static const values = <DhaiyaOutKindEnum>[
    kantaka,
    ashtama,
  ];

  static DhaiyaOutKindEnum? fromJson(dynamic value) => DhaiyaOutKindEnumTypeTransformer().decode(value);

  static List<DhaiyaOutKindEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DhaiyaOutKindEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DhaiyaOutKindEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [DhaiyaOutKindEnum] to String,
/// and [decode] dynamic data back to [DhaiyaOutKindEnum].
class DhaiyaOutKindEnumTypeTransformer {
  factory DhaiyaOutKindEnumTypeTransformer() => _instance ??= const DhaiyaOutKindEnumTypeTransformer._();

  const DhaiyaOutKindEnumTypeTransformer._();

  String encode(DhaiyaOutKindEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a DhaiyaOutKindEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  DhaiyaOutKindEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'kantaka': return DhaiyaOutKindEnum.kantaka;
        case r'ashtama': return DhaiyaOutKindEnum.ashtama;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [DhaiyaOutKindEnumTypeTransformer] instance.
  static DhaiyaOutKindEnumTypeTransformer? _instance;
}


