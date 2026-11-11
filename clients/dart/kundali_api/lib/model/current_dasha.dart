//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class CurrentDasha {
  /// Returns a new [CurrentDasha] instance.
  CurrentDasha({
    required this.system,
    required this.at,
    this.periods = const [],
  });

  DashaSystem system;

  DateTime at;

  List<DashaPeriod> periods;

  @override
  bool operator ==(Object other) => identical(this, other) || other is CurrentDasha &&
    other.system == system &&
    other.at == at &&
    _deepEquality.equals(other.periods, periods);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (system.hashCode) +
    (at.hashCode) +
    (periods.hashCode);

  @override
  String toString() => 'CurrentDasha[system=$system, at=$at, periods=$periods]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'system'] = this.system;
      json[r'at'] = this.at.toUtc().toIso8601String();
      json[r'periods'] = this.periods;
    return json;
  }

  /// Returns a new [CurrentDasha] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static CurrentDasha? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "CurrentDasha[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "CurrentDasha[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return CurrentDasha(
        system: DashaSystem.fromJson(json[r'system'])!,
        at: mapDateTime(json, r'at', r'')!,
        periods: DashaPeriod.listFromJson(json[r'periods']),
      );
    }
    return null;
  }

  static List<CurrentDasha> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <CurrentDasha>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = CurrentDasha.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, CurrentDasha> mapFromJson(dynamic json) {
    final map = <String, CurrentDasha>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = CurrentDasha.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of CurrentDasha-objects as value to a dart map
  static Map<String, List<CurrentDasha>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<CurrentDasha>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = CurrentDasha.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'system',
    'at',
    'periods',
  };
}

