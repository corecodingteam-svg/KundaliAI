//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class EventOut {
  /// Returns a new [EventOut] instance.
  EventOut({
    required this.kind,
    required this.date,
    required this.planet,
    required this.text,
  });

  String kind;

  DateTime? date;

  String? planet;

  String text;

  @override
  bool operator ==(Object other) => identical(this, other) || other is EventOut &&
    other.kind == kind &&
    other.date == date &&
    other.planet == planet &&
    other.text == text;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (kind.hashCode) +
    (date == null ? 0 : date!.hashCode) +
    (planet == null ? 0 : planet!.hashCode) +
    (text.hashCode);

  @override
  String toString() => 'EventOut[kind=$kind, date=$date, planet=$planet, text=$text]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'kind'] = this.kind;
    if (this.date != null) {
      json[r'date'] = _dateFormatter.format(this.date!.toUtc());
    } else {
      json[r'date'] = null;
    }
    if (this.planet != null) {
      json[r'planet'] = this.planet;
    } else {
      json[r'planet'] = null;
    }
      json[r'text'] = this.text;
    return json;
  }

  /// Returns a new [EventOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static EventOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "EventOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "EventOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return EventOut(
        kind: mapValueOfType<String>(json, r'kind')!,
        date: mapDateTime(json, r'date', r''),
        planet: mapValueOfType<String>(json, r'planet'),
        text: mapValueOfType<String>(json, r'text')!,
      );
    }
    return null;
  }

  static List<EventOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <EventOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = EventOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, EventOut> mapFromJson(dynamic json) {
    final map = <String, EventOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = EventOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of EventOut-objects as value to a dart map
  static Map<String, List<EventOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<EventOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = EventOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'kind',
    'date',
    'planet',
    'text',
  };
}

