//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class SadeSatiOut {
  /// Returns a new [SadeSatiOut] instance.
  SadeSatiOut({
    required this.number,
    required this.start,
    required this.end,
    required this.ageStart,
    required this.ageEnd,
    required this.current,
    required this.past,
    this.phases = const [],
  });

  int number;

  DateTime start;

  DateTime end;

  num ageStart;

  num ageEnd;

  bool current;

  bool past;

  List<SadeSatiPhaseOut> phases;

  @override
  bool operator ==(Object other) => identical(this, other) || other is SadeSatiOut &&
    other.number == number &&
    other.start == start &&
    other.end == end &&
    other.ageStart == ageStart &&
    other.ageEnd == ageEnd &&
    other.current == current &&
    other.past == past &&
    _deepEquality.equals(other.phases, phases);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (number.hashCode) +
    (start.hashCode) +
    (end.hashCode) +
    (ageStart.hashCode) +
    (ageEnd.hashCode) +
    (current.hashCode) +
    (past.hashCode) +
    (phases.hashCode);

  @override
  String toString() => 'SadeSatiOut[number=$number, start=$start, end=$end, ageStart=$ageStart, ageEnd=$ageEnd, current=$current, past=$past, phases=$phases]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'number'] = this.number;
      json[r'start'] = _dateFormatter.format(this.start.toUtc());
      json[r'end'] = _dateFormatter.format(this.end.toUtc());
      json[r'age_start'] = this.ageStart;
      json[r'age_end'] = this.ageEnd;
      json[r'current'] = this.current;
      json[r'past'] = this.past;
      json[r'phases'] = this.phases;
    return json;
  }

  /// Returns a new [SadeSatiOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static SadeSatiOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "SadeSatiOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "SadeSatiOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return SadeSatiOut(
        number: mapValueOfType<int>(json, r'number')!,
        start: mapDateTime(json, r'start', r'')!,
        end: mapDateTime(json, r'end', r'')!,
        ageStart: num.parse('${json[r'age_start']}'),
        ageEnd: num.parse('${json[r'age_end']}'),
        current: mapValueOfType<bool>(json, r'current')!,
        past: mapValueOfType<bool>(json, r'past')!,
        phases: SadeSatiPhaseOut.listFromJson(json[r'phases']),
      );
    }
    return null;
  }

  static List<SadeSatiOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <SadeSatiOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = SadeSatiOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, SadeSatiOut> mapFromJson(dynamic json) {
    final map = <String, SadeSatiOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = SadeSatiOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of SadeSatiOut-objects as value to a dart map
  static Map<String, List<SadeSatiOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<SadeSatiOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = SadeSatiOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'number',
    'start',
    'end',
    'age_start',
    'age_end',
    'current',
    'past',
    'phases',
  };
}

