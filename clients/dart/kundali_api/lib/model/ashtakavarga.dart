//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Ashtakavarga {
  /// Returns a new [Ashtakavarga] instance.
  Ashtakavarga({
    this.bhinnashtakavarga = const {},
    this.sarvashtakavarga = const [],
    required this.total,
  });

  Map<String, Object> bhinnashtakavarga;

  List<int> sarvashtakavarga;

  /// Always 337
  int total;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Ashtakavarga &&
    _deepEquality.equals(other.bhinnashtakavarga, bhinnashtakavarga) &&
    _deepEquality.equals(other.sarvashtakavarga, sarvashtakavarga) &&
    other.total == total;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (bhinnashtakavarga.hashCode) +
    (sarvashtakavarga.hashCode) +
    (total.hashCode);

  @override
  String toString() => 'Ashtakavarga[bhinnashtakavarga=$bhinnashtakavarga, sarvashtakavarga=$sarvashtakavarga, total=$total]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'bhinnashtakavarga'] = this.bhinnashtakavarga;
      json[r'sarvashtakavarga'] = this.sarvashtakavarga;
      json[r'total'] = this.total;
    return json;
  }

  /// Returns a new [Ashtakavarga] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Ashtakavarga? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Ashtakavarga[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Ashtakavarga[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Ashtakavarga(
        bhinnashtakavarga: mapCastOfType<String, Object>(json, r'bhinnashtakavarga')!,
        sarvashtakavarga: json[r'sarvashtakavarga'] is Iterable
            ? (json[r'sarvashtakavarga'] as Iterable).cast<int>().toList(growable: false)
            : const [],
        total: mapValueOfType<int>(json, r'total')!,
      );
    }
    return null;
  }

  static List<Ashtakavarga> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Ashtakavarga>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Ashtakavarga.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Ashtakavarga> mapFromJson(dynamic json) {
    final map = <String, Ashtakavarga>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Ashtakavarga.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Ashtakavarga-objects as value to a dart map
  static Map<String, List<Ashtakavarga>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Ashtakavarga>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Ashtakavarga.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'bhinnashtakavarga',
    'sarvashtakavarga',
    'total',
  };
}

