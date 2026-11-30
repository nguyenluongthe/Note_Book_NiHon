/**
 * Google Cloud Firestore REST API Client for Cloudflare Workers
 * Uses Firebase REST API with Project ID and optional API key
 */

export class FirestoreClient {
  constructor(projectId, apiKey = null) {
    this.projectId = projectId;
    this.apiKey = apiKey;
    this.baseUrl = `https://firestore.googleapis.com/v1/projects/${projectId}/databases/(default)/documents`;
  }

  getUrl(path, queryParams = {}) {
    const params = new URLSearchParams(queryParams);
    if (this.apiKey) {
      params.append('key', this.apiKey);
    }
    const qs = params.toString();
    return `${this.baseUrl}${path}${qs ? '?' + qs : ''}`;
  }

  // Convert JS object to Firestore document format
  encodeDoc(obj) {
    const fields = {};
    for (const [key, val] of Object.entries(obj)) {
      fields[key] = this.encodeValue(val);
    }
    return { fields };
  }

  encodeValue(val) {
    if (val === null || val === undefined) return { nullValue: null };
    if (typeof val === 'boolean') return { booleanValue: val };
    if (typeof val === 'number') {
      return Number.isInteger(val) ? { integerValue: String(val) } : { doubleValue: val };
    }
    if (typeof val === 'string') return { stringValue: val };
    if (Array.isArray(val)) {
      return { arrayValue: { values: val.map(v => this.encodeValue(v)) } };
    }
    if (typeof val === 'object') {
      const mapFields = {};
      for (const [k, v] of Object.entries(val)) {
        mapFields[k] = this.encodeValue(v);
      }
      return { mapValue: { fields: mapFields } };
    }
    return { stringValue: String(val) };
  }

  // Convert Firestore document format to clean JS object
  decodeDoc(doc) {
    if (!doc || !doc.fields) return null;
    const res = { id: doc.name.split('/').pop() };
    for (const [key, valObj] of Object.entries(doc.fields)) {
      res[key] = this.decodeValue(valObj);
    }
    return res;
  }

  decodeValue(valObj) {
    if (!valObj) return null;
    if ('stringValue' in valObj) return valObj.stringValue;
    if ('integerValue' in valObj) return parseInt(valObj.integerValue, 10);
    if ('doubleValue' in valObj) return parseFloat(valObj.doubleValue);
    if ('booleanValue' in valObj) return valObj.booleanValue;
    if ('nullValue' in valObj) return null;
    if ('timestampValue' in valObj) return valObj.timestampValue;
    if ('arrayValue' in valObj) {
      return (valObj.arrayValue.values || []).map(v => this.decodeValue(v));
    }
    if ('mapValue' in valObj) {
      const res = {};
      for (const [k, v] of Object.entries(valObj.mapValue.fields || {})) {
        res[k] = this.decodeValue(v);
      }
      return res;
    }
    return null;
  }

  // Get single document
  async getDoc(collection, docId) {
    try {
      const resp = await fetch(this.getUrl(`/${collection}/${docId}`));
      if (resp.status === 404) return null;
      if (!resp.ok) throw new Error(`Firestore error: ${resp.status}`);
      const data = await resp.json();
      return this.decodeDoc(data);
    } catch (err) {
      console.warn(`Firestore getDoc error (${collection}/${docId}):`, err);
      return null;
    }
  }

  // List documents in collection
  async listDocs(collection, pageSize = 300) {
    try {
      const resp = await fetch(this.getUrl(`/${collection}`, { pageSize }));
      if (!resp.ok) return [];
      const data = await resp.json();
      if (!data.documents) return [];
      return data.documents.map(d => this.decodeDoc(d));
    } catch (err) {
      console.warn(`Firestore listDocs error (${collection}):`, err);
      return [];
    }
  }

  // Save or Update document (Upsert)
  async setDoc(collection, docId, data) {
    const payload = this.encodeDoc({
      ...data,
      updated_at: new Date().toISOString()
    });
    const resp = await fetch(this.getUrl(`/${collection}/${docId}`), {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!resp.ok) {
      const err = await resp.text();
      throw new Error(`Firestore setDoc failed: ${resp.status} - ${err}`);
    }
    const saved = await resp.json();
    return this.decodeDoc(saved);
  }

  // Create document with auto ID
  async addDoc(collection, data) {
    const payload = this.encodeDoc({
      ...data,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    });
    const resp = await fetch(this.getUrl(`/${collection}`), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    if (!resp.ok) {
      const err = await resp.text();
      throw new Error(`Firestore addDoc failed: ${resp.status} - ${err}`);
    }
    const saved = await resp.json();
    return this.decodeDoc(saved);
  }

  // Delete document
  async deleteDoc(collection, docId) {
    const resp = await fetch(this.getUrl(`/${collection}/${docId}`), {
      method: 'DELETE'
    });
    return resp.ok;
  }
}
