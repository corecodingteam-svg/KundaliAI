//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class DashaPeriod {
  /// Returns a new [DashaPeriod] instance.
  DashaPeriod({
    required this.system,
    required this.level,
    required this.lord,
    required this.name,
    this.path = const [],
    required this.start,
    required this.end,
  });

  DashaSystem system;

  /// Minimum value: 1
  /// Maximum value: 5
  int level;

  /// Ruling planet (for Yogini: the yogini's planet)
  Planet lord;

  /// Planet key, or yogini key for Yogini dasha
  String name;

  /// Names from Maha down to this period
  List<String> path;

  /// UTC, inclusive
  DateTime start;

  /// UTC, exclusive
  DateTime end;

  @override
  bool operator ==(Object other) => identical(this, other) || other is DashaPeriod &&
    other.system == system &&
    other.level == level &&
    other.lord == lord &&
    other.name == name &&
    _deepEquality.equals(other.path, path) &&
    other.start == start &&
    other.end == end;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (system.hashCode) +
    (level.hashCode) +
    (lord.hashCode) +
    (name.hashCode) +
    (path.hashCode) +
    (start.hashCode) +
    (end.hashCode);

  @override
  String toString() => 'DashaPeriod[system=$system, level=$level, lord=$lord, name=$name, path=$path, start=$start, end=$end]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'system'] = this.system;
      json[r'level'] = this.level;
      json[r'lord'] = this.lord;
      json[r'name'] = this.name;
      json[r'path'] = this.path;
      json[r'start'] = this.start.toUtc().toIso8601String();
      json[r'end'] = this.end.toUtc().toIso8601String();
    return json;
  }

  /// Returns a new [DashaPeriod] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static DashaPeriod? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "DashaPeriod[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "DashaPeriod[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return DashaPeriod(
        system: DashaSystem.fromJson(json[r'system'])!,
        level: mapValueOfType<int>(json, r'level')!,
        lord: Planet.fromJson(json[r'lord'])!,
        name: mapValueOfType<String>(json, r'name')!,
        path: json[r'path'] is Iterable
            ? (json[r'path'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        start: mapDateTime(json, r'start', r'')!,
        end: mapDateTime(json, r'end', r'')!,
      );
    }
    return null;
  }

  static List<DashaPeriod> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DashaPeriod>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DashaPeriod.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, DashaPeriod> mapFromJson(dynamic json) {
    final map = <String, DashaPeriod>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = DashaPeriod.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of DashaPeriod-objects as value to a dart map
  static Map<String, List<DashaPeriod>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<DashaPeriod>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = DashaPeriod.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'system',
    'level',
    'lord',
    'name',
    'path',
    'start',
    'end',
  };
}

