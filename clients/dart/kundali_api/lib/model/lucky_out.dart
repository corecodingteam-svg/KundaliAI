//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class LuckyOut {
  /// Returns a new [LuckyOut] instance.
  LuckyOut({
    required this.date,
    required this.planet,
    required this.planetName,
    required this.colourKey,
    required this.colour,
    required this.number,
    required this.timeWindow,
    required this.rule,
  });

  DateTime date;

  String planet;

  String planetName;

  String colourKey;

  String colour;

  int number;

  TimeWindowOut? timeWindow;

  /// Why this planet was chosen (localised)
  String rule;

  @override
  bool operator ==(Object other) => identical(this, other) || other is LuckyOut &&
    other.date == date &&
    other.planet == planet &&
    other.planetName == planetName &&
    other.colourKey == colourKey &&
    other.colour == colour &&
    other.number == number &&
    other.timeWindow == timeWindow &&
    other.rule == rule;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (date.hashCode) +
    (planet.hashCode) +
    (planetName.hashCode) +
    (colourKey.hashCode) +
    (colour.hashCode) +
    (number.hashCode) +
    (timeWindow == null ? 0 : timeWindow!.hashCode) +
    (rule.hashCode);

  @override
  String toString() => 'LuckyOut[date=$date, planet=$planet, planetName=$planetName, colourKey=$colourKey, colour=$colour, number=$number, timeWindow=$timeWindow, rule=$rule]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'date'] = _dateFormatter.format(this.date.toUtc());
      json[r'planet'] = this.planet;
      json[r'planet_name'] = this.planetName;
      json[r'colour_key'] = this.colourKey;
      json[r'colour'] = this.colour;
      json[r'number'] = this.number;
    if (this.timeWindow != null) {
      json[r'time_window'] = this.timeWindow;
    } else {
      json[r'time_window'] = null;
    }
      json[r'rule'] = this.rule;
    return json;
  }

  /// Returns a new [LuckyOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static LuckyOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "LuckyOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "LuckyOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return LuckyOut(
        date: mapDateTime(json, r'date', r'')!,
        planet: mapValueOfType<String>(json, r'planet')!,
        planetName: mapValueOfType<String>(json, r'planet_name')!,
        colourKey: mapValueOfType<String>(json, r'colour_key')!,
        colour: mapValueOfType<String>(json, r'colour')!,
        number: mapValueOfType<int>(json, r'number')!,
        timeWindow: TimeWindowOut.fromJson(json[r'time_window']),
        rule: mapValueOfType<String>(json, r'rule')!,
      );
    }
    return null;
  }

  static List<LuckyOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LuckyOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LuckyOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, LuckyOut> mapFromJson(dynamic json) {
    final map = <String, LuckyOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = LuckyOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of LuckyOut-objects as value to a dart map
  static Map<String, List<LuckyOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<LuckyOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = LuckyOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'date',
    'planet',
    'planet_name',
    'colour_key',
    'colour',
    'number',
    'time_window',
    'rule',
  };
}

