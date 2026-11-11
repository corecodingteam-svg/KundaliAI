//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class PendingFeedbackPageResponse {
  /// Returns a new [PendingFeedbackPageResponse] instance.
  PendingFeedbackPageResponse({
    required this.meta,
    required this.data,
  });

  Meta meta;

  PendingFeedbackPage data;

  @override
  bool operator ==(Object other) => identical(this, other) || other is PendingFeedbackPageResponse &&
    other.meta == meta &&
    other.data == data;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (meta.hashCode) +
    (data.hashCode);

  @override
  String toString() => 'PendingFeedbackPageResponse[meta=$meta, data=$data]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'meta'] = this.meta;
      json[r'data'] = this.data;
    return json;
  }

  /// Returns a new [PendingFeedbackPageResponse] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static PendingFeedbackPageResponse? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "PendingFeedbackPageResponse[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "PendingFeedbackPageResponse[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return PendingFeedbackPageResponse(
        meta: Meta.fromJson(json[r'meta'])!,
        data: PendingFeedbackPage.fromJson(json[r'data'])!,
      );
    }
    return null;
  }

  static List<PendingFeedbackPageResponse> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <PendingFeedbackPageResponse>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = PendingFeedbackPageResponse.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, PendingFeedbackPageResponse> mapFromJson(dynamic json) {
    final map = <String, PendingFeedbackPageResponse>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = PendingFeedbackPageResponse.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of PendingFeedbackPageResponse-objects as value to a dart map
  static Map<String, List<PendingFeedbackPageResponse>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<PendingFeedbackPageResponse>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = PendingFeedbackPageResponse.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'meta',
    'data',
  };
}

